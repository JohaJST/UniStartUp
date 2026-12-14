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
| `DJANGO_UPLOAD_IMAGE_MAX_SIDE` | нет | максимум длинной стороны загружаемой картинки в px, по умолчанию 2560 |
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

```nginx
server {
    listen 80;
    server_name unigo.uz www.unigo.uz;
    return 301 https://unigo.uz$request_uri;
}

server {
    listen 443 ssl http2;
    server_name unigo.uz;
    # сертификат: certbot --nginx
    ssl_protocols TLSv1.2 TLSv1.3;
    client_max_body_size 200m;          # размер загрузок из админки не ограничен кодом; лимит задаёт nginx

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

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

`DJANGO_NUM_PROXIES=1` (по умолчанию) соответствует одному nginx. Если перед nginx стоит ещё CDN/балансировщик — увеличить.

gunicorn: `gunicorn src.wsgi -b 127.0.0.1:8000 -w 3` под systemd, от отдельного пользователя без прав на запись в код.

## 4. Что уже защищено в коде

- Секреты только из окружения; `DEBUG` выключен по умолчанию; `ALLOWED_HOSTS` обязателен.
- HTTPS: редирект, HSTS, cookie `Secure`/`HttpOnly`/`SameSite`, префикс `__Host-` у сессии и CSRF.
- Заголовки: CSP (скрипты только свои и с одноразовым nonce, без `unsafe-inline`/`eval`, без inline-обработчиков), `X-Frame-Options: DENY`, `frame-ancestors 'none'`, `nosniff`, `Referrer-Policy`, `Permissions-Policy`, COOP.
- Админка на своём адресе; вход ограничен: 10 попыток за 15 минут с IP и 20 на одно имя; пароль от 12 символов; сессия 12 часов.
- XSS: автоэкранирование шаблонов, `|safe` и `autoescape off` запрещены тестом; JS-вывод через `escapeHTML`; внешние ссылки с `noopener`.
- CSRF включён на всех POST. SQL только через ORM.
- Загрузки: изображения jpg/png/webp/gif/avif/svg и PDF (с проверкой сигнатуры `%PDF-`), размер кодом не ограничен. Безопасность SVG: `/media/` отдаётся с `CSP: sandbox` и `nosniff` (скрипты внутри не исполняются), а в `<img>` их нет по определению.
- Картинки: при загрузке JPEG/PNG автоматически конвертируются в WebP (`core/imaging.py`). JPEG -> lossy, качество 85; PNG с прозрачностью и логотипы -> lossless; длинная сторона режется до 2560 px; EXIF-метаданные (GPS) не сохраняются. SVG, WebP, GIF, AVIF не трогаем, а если WebP получился не меньше исходника, остаётся оригинал. Путь в БД меняется на `.webp`, nginx отдаёт его как `image/webp` (стандартный `mime.types`), CSP `/media/` и `img-src 'self'` менять не нужно.
- Админка не тянет скрипты с CDN: jQuery UI лежит в `static/vendor/jquery-ui/` (версия 1.13.3).
- Логи в stdout без тел запросов и персональных данных.
- Зависимости зафиксированы (`requirements.txt`), `pip-audit` в CI; миграции в git.

## 5. Что остаётся на стороне сервера

Firewall (открыты только 80/443/SSH по ключам), `fail2ban` для SSH, автообновления ОС, бэкап БД (`pg_dump` раз в сутки) и `media/` вне сервера, 2FA на хостинге/домене, мониторинг сертификата.

## 6. Конвертация уже загруженных картинок (один раз после обновления)

```
python manage.py optimize_images --dry-run      # отчёт: что и насколько уменьшится, ничего не меняет
python manage.py optimize_images                # конвертирует, пути в БД -> .webp, старые файлы остаются
python manage.py optimize_images --delete-old    # то же и удаляет старые файлы
```

Рекомендуется сначала `--dry-run`, потом без флагов, проверить сайт, и только после этого `--delete-old` (старые файлы нужны, если откатываетесь). Команда идемпотентна. Перед массовым запуском сделайте бэкап `media/` и БД. `load_unigo_seed` копирует логотипы из `static/` в исходном формате и прописывает прежние пути, поэтому после повторного seed запустите `optimize_images` снова.
