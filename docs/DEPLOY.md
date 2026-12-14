# Развёртывание UniGo и безопасность

Схема: **nginx** (HTTPS, статика, `/media/`) → **gunicorn** (Django) → **PostgreSQL**.

## 1. Переменные окружения

Полный список с примерами — в `.env.example`. На сервере их задают в окружении сервиса (systemd `EnvironmentFile=`, права `600`), файл `.env` в git не попадает.

| Переменная | Обязательна | Что делает |
|---|---|---|
| `DJANGO_SECRET_KEY` | да | случайный ключ от 50 символов; без него сервер не стартует |
| `DJANGO_ALLOWED_HOSTS` | да | домены через запятую |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | да | `https://домен` через запятую |
| `DJANGO_ADMIN_URL` | да | свой адрес админки, например `panel-k3x9f2q8w1/` (стандартный `admin/` в проде запрещён) |
| `DJANGO_DB_NAME/USER/PASSWORD/HOST/PORT` | да | PostgreSQL (SQLite только при `DJANGO_DEBUG=1`) |
| `DJANGO_BEHIND_PROXY` | за nginx: `1` | доверять `X-Forwarded-Proto` и брать IP клиента из `X-Forwarded-For` |
| `DJANGO_HSTS_SECONDS` | нет | по умолчанию 3600; после проверки HTTPS поднять до `31536000` |
| `DJANGO_DEBUG` | нет | **по умолчанию выключен**; `1` только локально |

Приложение само отказывается стартовать при DEBUG-режиме без ключа, с коротким/`django-insecure` ключом, без хостов, с админкой на `/admin/` или без PostgreSQL.

## 2. Каждый релиз

```
pip install -r requirements.txt
python manage.py makemigrations       # файлов миграций в git нет: схема создаётся на сервере
python manage.py migrate
python manage.py createcachetable      # один раз: таблица счётчиков лимитов
python manage.py collectstatic --noinput
sudo systemctl restart unigo
python manage.py check --deploy
```

Первый запуск: `python manage.py createsuperuser` (пароль от 12 символов), затем `python manage.py load_unigo_seed` (идемпотентна: повторный запуск обновляет данные).

**Миграции не хранятся в git** (`core/migrations/*` в `.gitignore`, кроме `__init__.py`). Порядок всегда: `makemigrations` → `migrate` → `load_unigo_seed`. Первый раз на уже существующей базе, где применялись старые закоммиченные миграции, пересоздайте базу (`DROP DATABASE`/`CREATE DATABASE`) и заново загрузите seed. Заявки (Lead) и пользователи при этом теряются. После изменения моделей на сервере `makemigrations` добавит новую миграцию рядом с созданными ранее; файлы в `core/migrations/` на сервере не удаляйте.
Перед обновлением зависимостей: `pip-audit -r requirements.txt` (то же делает CI).

## 3. nginx (пример)

Кроме проксирования здесь живёт защита от перебора и DDoS уровня соединений: лимиты частоты, таймауты против slowloris, малый размер тела для всего, кроме админки. Код считает лимиты по IP только для входа в админку и заявок; всё остальное (страницы, API экзамена) ограничивает nginx.

```nginx
# --- http { } ---
server_tokens off;
limit_req_zone  $binary_remote_addr zone=site:10m  rate=10r/s;
limit_req_zone  $binary_remote_addr zone=lead:10m  rate=6r/m;      # заявки
limit_req_zone  $binary_remote_addr zone=login:10m rate=12r/m;     # вход в админку
limit_conn_zone $binary_remote_addr zone=perip:10m;
limit_req_status  429;
limit_conn_status 429;

# Неизвестный Host (сканеры по IP) — обрываем соединение
server {
    listen 80 default_server;
    listen 443 ssl default_server;
    ssl_reject_handshake on;
    return 444;
}

server {
    listen 80;
    server_name unigo.uz www.unigo.uz;
    return 301 https://unigo.uz$request_uri;
}

server {
    listen 443 ssl;
    http2 on;
    server_name unigo.uz;
    # сертификат: certbot --nginx
    ssl_protocols TLSv1.2 TLSv1.3;

    # Slowloris и медленные клиенты
    client_header_timeout 10s;
    client_body_timeout   10s;
    send_timeout          15s;
    keepalive_timeout     15s;
    large_client_header_buffers 4 8k;
    client_max_body_size 64k;            # всё, кроме админки, принимает только маленькие тела
    limit_conn perip 30;

    location /static/ {
        alias /srv/unigo/staticfiles/;
        expires 7d;
        add_header X-Content-Type-Options nosniff always;
    }

    # Загрузки админки отдаём как данные: ни HTML, ни скрипты в них не исполняются.
    location /media/ {
        alias /srv/unigo/media/;
        autoindex off;
        add_header X-Content-Type-Options nosniff always;
        add_header Content-Security-Policy "default-src 'none'; style-src 'unsafe-inline'; sandbox" always;
        add_header Content-Disposition "inline" always;
    }

    # Заявки: не чаще 6 в минуту с адреса (всплеск до 3)
    location = /api/lead/ {
        limit_req zone=lead burst=3 nodelay;
        include /etc/nginx/unigo-proxy.conf;
    }

    # Вход в админку (замените на свой DJANGO_ADMIN_URL). Загрузки файлов идут на любые адреса админки,
    # поэтому большой лимит тела только здесь; при желании добавьте allow <ваш IP>; deny all;
    location = /panel-k3x9f2q8w1/login/ {
        limit_req zone=login burst=5 nodelay;
        include /etc/nginx/unigo-proxy.conf;
    }
    location /panel-k3x9f2q8w1/ {
        client_max_body_size 200m;       # размер загрузок из админки не ограничен кодом; лимит задаёт nginx
        include /etc/nginx/unigo-proxy.conf;
    }

    location / {
        limit_req zone=site burst=30 nodelay;
        include /etc/nginx/unigo-proxy.conf;
    }
}
```

`/etc/nginx/unigo-proxy.conf` (общие строки прокси):

```nginx
proxy_pass http://127.0.0.1:8000;
proxy_set_header Host $host;
proxy_set_header X-Forwarded-Proto $scheme;
proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
proxy_read_timeout 30s;
proxy_connect_timeout 5s;
```

`DJANGO_NUM_PROXIES=1` (по умолчанию) соответствует одному nginx. Если перед nginx стоит ещё CDN/балансировщик (например, Cloudflare) — увеличить до 2, иначе все посетители будут выглядеть как один IP и лимиты сработают на всех сразу. Тогда же в nginx включите `real_ip_header CF-Connecting-IP; set_real_ip_from <диапазоны Cloudflare>;` и закройте порт 443 для всех, кроме Cloudflare.

gunicorn под systemd, от отдельного пользователя без прав на запись в код. Пример `/etc/systemd/system/unigo.service`:

```ini
[Unit]
Description=UniGo (gunicorn)
After=network.target postgresql.service

[Service]
User=unigo
WorkingDirectory=/srv/unigo/app
EnvironmentFile=/etc/unigo.env
ExecStart=/srv/unigo/venv/bin/gunicorn src.wsgi -b 127.0.0.1:8000 -w 3 --timeout 30 \
  --limit-request-line 4094 --limit-request-fields 50 --limit-request-field_size 8190 \
  --max-requests 2000 --max-requests-jitter 200
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

nginx читает `/media/` и `staticfiles/`; пользователю `unigo` нужна запись в `media/`.

## 4. Что уже защищено в коде

- Секреты только из окружения; `DEBUG` выключен по умолчанию; `ALLOWED_HOSTS` обязателен.
- HTTPS: редирект, HSTS, cookie `Secure`/`HttpOnly`/`SameSite`, префикс `__Host-` у сессии и CSRF.
- Заголовки: CSP (скрипты только свои и с одноразовым nonce, без `unsafe-inline`/`eval`, без inline-обработчиков), `X-Frame-Options: DENY`, `frame-ancestors 'none'`, `nosniff`, `Referrer-Policy`, `Permissions-Policy`, COOP.
- Админка на своём адресе; вход ограничен: 10 попыток за 15 минут с IP и 20 на одно имя; пароль от 12 символов; сессия 12 часов.
- XSS: автоэкранирование шаблонов, `|safe` и `autoescape off` запрещены тестом; JS-вывод через `escapeHTML`; внешние ссылки с `noopener`.
- CSRF включён на всех POST. SQL только через ORM.
- Загрузки: изображения jpg/png/webp/gif/avif/svg и PDF (с проверкой сигнатуры `%PDF-`), размер кодом не ограничен. Безопасность SVG: `/media/` отдаётся с `CSP: sandbox` и `nosniff` (скрипты внутри не исполняются), а в `<img>` их нет по определению.
- Админка не тянет скрипты с CDN: jQuery UI лежит в `static/vendor/jquery-ui/` (версия 1.13.3).
- Логи в stdout без тел запросов и персональных данных.
- Зависимости зафиксированы (`requirements.txt`), `pip-audit` в CI; файлов миграций в git нет (см. раздел 2).
- Страницы ошибок: 400/403/CSRF/404/405/429 — `templates/errors/page.html` (стиль сайта, 3 языка, обе темы, JSON для `/api/`); 500 и 503 — автономные `templates/500.html`, `503.html` без БД, статики и скриптов. Техработы: `DJANGO_MAINTENANCE=1` (503 + Retry-After, админка и статика работают). Код — `core/error_views.py`.

## 5. Что остаётся на стороне сервера

Firewall (открыты только 80/443/SSH по ключам), `fail2ban` для SSH и для повторных 429 (пример ниже), автообновления ОС, бэкап БД (`pg_dump` раз в сутки) и `media/` вне сервера, 2FA на хостинге/домене, мониторинг сертификата.

## 6. Чек-лист выкладки

1. `.env`/окружение заполнено по `.env.example` (ключ, хосты, CSRF-origins, `DJANGO_ADMIN_URL`, PostgreSQL, `DJANGO_BEHIND_PROXY=1`).
2. `pip install -r requirements.txt`, `makemigrations`, `migrate`, `createcachetable`, `collectstatic --noinput`.
3. Первый раз: `createsuperuser`, `load_unigo_seed`.
4. `python manage.py check --deploy`: допустимы только предупреждения про `HSTS_INCLUDE_SUBDOMAINS`/`PRELOAD` (включать осознанно, после проверки HTTPS на всех поддоменах).
5. HTTPS работает, `http://` редиректит на `https://`, `/admin/` отдаёт 404, админка на своём адресе.
6. Главная, направления, вузы, пробный экзамен и результат открываются на uz/ru/en; заявка с `prep-course.html` попадает в админку (Lead).
7. `/media/` отдаёт заголовок `Content-Security-Policy: ... sandbox`; `/static/` отдаёт nginx.
8. Включены бэкапы БД и `media/`; HSTS поднят до `31536000` после проверки.

## 7. fail2ban для nginx (повторные 429 и сканеры)

`/etc/fail2ban/filter.d/nginx-limit-req.conf` (если нет в поставке):

```ini
[Definition]
failregex = limiting requests, excess:.* by zone .*client: <HOST>
ignoreregex =
```

`/etc/fail2ban/jail.d/unigo.local`:

```ini
[nginx-limit-req]
enabled  = true
port     = http,https
logpath  = /var/log/nginx/error.log
maxretry = 20
findtime = 300
bantime  = 3600

[sshd]
enabled = true
```

Журнал приложения (gunicorn → journald) содержит строки `lead rejected reason=...`; по ним удобно настроить оповещение при всплеске.
Подробный разбор рисков и остаточных вопросов — `docs/SECURITY-AUDIT.md`.
