# Развёртывание UniGo и безопасность

Схема: **nginx** (HTTPS, статика, `/media/`) → **gunicorn** (Django) → **PostgreSQL**.

Бета-версия на бесплатном PythonAnywhere (SQLite) и перенос данных в PostgreSQL: [DEPLOY-PYTHONANYWHERE.md](DEPLOY-PYTHONANYWHERE.md).

## 1. Переменные окружения

Полный список с примерами — в `.env.example`. На сервере их задают в окружении сервиса (systemd `EnvironmentFile=`, права `600`), файл `.env` в git не попадает.

| Переменная | Обязательна | Что делает |
|---|---|---|
| `DJANGO_SECRET_KEY` | да | случайный ключ от 50 символов; без него сервер не стартует |
| `DJANGO_ALLOWED_HOSTS` | да | домены через запятую |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | да | `https://домен` через запятую |
| `DJANGO_ADMIN_URL` | да | свой адрес админки, например `panel-k3x9f2q8w1/` (стандартный `admin/` в проде запрещён) |
| `DJANGO_DB_NAME/USER/PASSWORD/HOST/PORT` | да | PostgreSQL (SQLite только при `DJANGO_DEBUG=1` или явном `DJANGO_ALLOW_SQLITE=1` для беты, см. `docs/DEPLOY-PYTHONANYWHERE.md`) |
| `DJANGO_ALLOW_SQLITE`, `DJANGO_SQLITE_PATH` | нет | бета на хостинге без PostgreSQL: разрешает SQLite в проде (DEBUG остаётся выключенным); путь к файлу БД. Если задан `DJANGO_DB_NAME`, берётся PostgreSQL |
| `DJANGO_BEHIND_PROXY` | за nginx: `1` | доверять `X-Forwarded-Proto` и брать IP клиента из `X-Forwarded-For` |
| `DJANGO_HSTS_SECONDS` | нет | по умолчанию 3600; после проверки HTTPS поднять до `31536000` |
| `DJANGO_SITE_URL` | рекомендуется | публичный адрес `https://unigo.uz` для sitemap, canonical и Open Graph (см. `docs/SEO.md`) |
| `DJANGO_UPLOAD_IMAGE_MAX_SIDE` | нет | максимум длинной стороны загружаемой картинки в px, по умолчанию 2560 |
| `DJANGO_SENTRY_DSN` | нет | адрес проекта Sentry; пусто — мониторинг ошибок выключен |
| `DJANGO_SENTRY_ENVIRONMENT`, `DJANGO_SENTRY_RELEASE`, `DJANGO_SENTRY_TRACES_RATE` | нет | метки окружения/релиза; трассировка по умолчанию 0 (выключена) |
| `DJANGO_UMAMI_WEBSITE_ID` | нет | ID сайта в Umami; пусто — аналитика выключена |
| `DJANGO_UMAMI_SCRIPT_URL` | нет | по умолчанию `https://cloud.umami.is/script.js`; для своего сервера Umami — его адрес (https) |
| `DJANGO_DEBUG` | нет | **по умолчанию выключен**; `1` только локально |

Приложение само отказывается стартовать при DEBUG-режиме без ключа, с коротким/`django-insecure` ключом, без хостов, с админкой на `/admin/` или без PostgreSQL (кроме явного `DJANGO_ALLOW_SQLITE=1`).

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

gunicorn под systemd, от отдельного пользователя без прав на запись в код. Пример `/etc/systemd/system/unigo.service`:

```ini
[Unit]
Description=UniGo (gunicorn)
After=network.target postgresql.service

[Service]
User=unigo
WorkingDirectory=/srv/unigo/app
EnvironmentFile=/etc/unigo.env
ExecStart=/srv/unigo/venv/bin/gunicorn src.wsgi -b 127.0.0.1:8000 -w 3 --timeout 30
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
- Картинки: при загрузке JPEG/PNG автоматически конвертируются в WebP (`core/imaging.py`). JPEG -> lossy, качество 85; PNG с прозрачностью и логотипы -> lossless; длинная сторона режется до 2560 px; EXIF-метаданные (GPS) не сохраняются. SVG, WebP, GIF, AVIF не трогаем, а если WebP получился не меньше исходника, остаётся оригинал. Путь в БД меняется на `.webp`, nginx отдаёт его как `image/webp` (стандартный `mime.types`), CSP `/media/` и `img-src 'self'` менять не нужно.
- Админка не тянет скрипты с CDN: jQuery UI лежит в `static/vendor/jquery-ui/` (версия 1.13.3).
- Логи в stdout без тел запросов и персональных данных.
- Зависимости зафиксированы (`requirements.txt`), `pip-audit` в CI; файлов миграций в git нет (см. раздел 2).
- Свои страницы 404 и 500 (`templates/404.html`, `500.html`); 500 не зависит от БД и контекста.

## 5. Что остаётся на стороне сервера

Firewall (открыты только 80/443/SSH по ключам), `fail2ban` для SSH, автообновления ОС, бэкап БД (`pg_dump` раз в сутки) и `media/` вне сервера, 2FA на хостинге/домене, мониторинг сертификата.

## 6. Чек-лист выкладки

1. `.env`/окружение заполнено по `.env.example` (ключ, хосты, CSRF-origins, `DJANGO_ADMIN_URL`, PostgreSQL, `DJANGO_BEHIND_PROXY=1`).
2. `pip install -r requirements.txt`, `makemigrations`, `migrate`, `createcachetable`, `collectstatic --noinput`.
3. Первый раз: `createsuperuser`, `load_unigo_seed`.
4. `python manage.py check --deploy`: допустимы только предупреждения про `HSTS_INCLUDE_SUBDOMAINS`/`PRELOAD` (включать осознанно, после проверки HTTPS на всех поддоменах).
5. HTTPS работает, `http://` редиректит на `https://`, `/admin/` отдаёт 404, админка на своём адресе.
6. Главная, направления, вузы, пробный экзамен и результат открываются на uz/ru/en; заявка с `prep-course.html` попадает в админку (Lead).
7. `/media/` отдаёт заголовок `Content-Security-Policy: ... sandbox`; `/static/` отдаёт nginx.
8. Включены бэкапы БД и `media/`; HSTS поднят до `31536000` после проверки.

## 7. Telegram-бот для админов и ежедневная копия БД

Приложение `tgbot`. Бот делает четыре вещи: пускает **суперпользователей Django** по логину и паролю, присылает **каждую новую заявку** с кнопками, по команде отдаёт **копию БД** и **CSV заявок**, а раз в сутки сам присылает копию БД.

### 7.1. Создать бота и запустить (пошагово)

1. В Telegram откройте **@BotFather** → `/newbot` → имя (например `UniGo Admin`) → username, оканчивающийся на `bot` (например `unigo_admin_bot`). BotFather пришлёт **токен** вида `123456789:AA...`. Токен — это пароль бота: никому не показывать, в git не класть.
2. Там же: `/setjoingroups` → бота → **Disable** (бот работает только в личных чатах; в группе пароль увидели бы все). `/setprivacy` менять не нужно.
3. В `.env` / окружение сервиса (`EnvironmentFile=`, права `600`) добавьте:
   ```
   DJANGO_TELEGRAM_BOT_TOKEN=123456789:AA...
   DJANGO_TELEGRAM_BACKUP_PASSWORD=<длинный пароль от 12 символов>
   ```
4. Обновите код и схему (на новой базе миграции создаются как обычно): `pip install -r requirements.txt && python manage.py makemigrations && python manage.py migrate`.
5. Systemd-сервис бота `/etc/systemd/system/unigo-bot.service` (запускать **ровно один** экземпляр):
   ```
   [Unit]
   Description=UniGo Telegram bot
   After=network-online.target postgresql.service

   [Service]
   User=unigo
   WorkingDirectory=/srv/unigo
   EnvironmentFile=/etc/unigo.env
   ExecStart=/srv/unigo/venv/bin/python manage.py run_telegram_bot
   Restart=always
   RestartSec=5

   [Install]
   WantedBy=multi-user.target
   ```
   `sudo systemctl daemon-reload && sudo systemctl enable --now unigo-bot`, логи: `journalctl -u unigo-bot -f`. Должна появиться строка «Бот @... запущен».
6. Откройте своего бота в Telegram → `/start` → `/login` → пришлите **username** и **пароль** суперпользователя Django (сообщение с паролем бот сразу удаляет). Готово: новые заявки приходят в этот чат. Каждый админ входит под своим суперпользователем.
7. Проверка: отправьте заявку с формы на сайте (в течение ~10 секунд придёт сообщение), затем `/export`.

Выйти — `/logout`. Отозвать доступ можно так: отключить пользователя в админке Django (снять «Активный» или «Статус суперпользователя») — бот перестанет ему отвечать и слать заявки при следующем обращении или рассылке; либо удалить запись в админке «Админы в Telegram».

### 7.2. Что умеет бот

| Команда / кнопка | Что делает |
|---|---|
| `/login`, `/logout` | вход и выход (подробнее ниже) |
| уведомление о заявке | имя, телефон, трек, время и кнопки «📞 Позвонить» и «✅ Обработана» (повторное нажатие возвращает заявку в новые, это же поле `is_processed` в админке) |
| `/leads` | последние 10 заявок с теми же кнопками |
| `/leads_csv` | все заявки файлом CSV (ячейки, начинающиеся с `= + - @`, экранируются от формул Excel) |
| `/export` | зашифрованная копия БД файлом прямо сейчас |

**Кнопка «Позвонить».** Telegram не принимает ссылки `tel:` в inline-кнопках (допустимы только `http(s)://` и `tg://`), поэтому кнопка присылает **контакт** (`sendContact`): на телефоне карточка контакта открывает звонок в одно касание. Кроме того, номер в тексте заявки Telegram сам делает кликабельным. Проверено тестами с заглушкой API; на живом Telegram проверьте на своём телефоне при первом запуске.

**Безопасность входа.** Проверка идёт через `django.contrib.auth.authenticate` (отключённый пользователь не войдёт), пускают только суперпользователей; сообщение с паролем удаляется сразу; лимит — 5 попыток за 15 минут с одного чата и 10 на одно имя; бот отвечает только в личных чатах; на каждое обращение и каждую рассылку доступ перепроверяется. Пароль в логи не попадает, токен вырезан из ошибок и логов (логгер `urllib3` на уровне WARNING).

### 7.3. Почему polling, а не webhook

Бот работает через long polling (`run_telegram_bot`). Вебхук потребовал бы публичный HTTPS-адрес, секрет в заголовке, новый маршрут в nginx и в CSP/CSRF-исключения. Для нескольких админов и одной-двух заявок в час это лишняя поверхность атаки, а polling ничего не открывает наружу (только исходящий HTTPS к `api.telegram.org`). Задержка уведомления — до 10 секунд. Заявки не теряются: приём заявки на сайте не зависит от бота, а бот шлёт те заявки, которых ещё нет в таблице отправленных (если бот был выключен или Telegram недоступен, он дошлёт заявки младше суток). Защита формы от спама и CSP не менялись.

Исходящий доступ к `api.telegram.org:443` на сервере должен быть открыт. Если у вас фаервол по allowlist, добавьте этот хост.

### 7.4. Ежедневная копия БД

Раз в сутки команда `python manage.py telegram_backup` делает снимок БД, кладёт в zip с шифрованием **AES-256** (пароль `DJANGO_TELEGRAM_BACKUP_PASSWORD`), сохраняет в `DJANGO_BACKUP_DIR` (права `700`/`600`), удаляет локальные копии старше `DJANGO_BACKUP_KEEP_DAYS` (14) и присылает архив всем админам в Telegram. Если копия не создалась, админам придёт предупреждение, а команда завершится с ошибкой (видно в `systemctl status`).

Расписание, systemd timer: `/etc/systemd/system/unigo-backup.service`
```
[Service]
Type=oneshot
User=unigo
WorkingDirectory=/srv/unigo
EnvironmentFile=/etc/unigo.env
ExecStart=/srv/unigo/venv/bin/python manage.py telegram_backup
```
и `/etc/systemd/system/unigo-backup.timer`
```
[Timer]
OnCalendar=*-*-* 03:30:00
Persistent=true
RandomizedDelaySec=300

[Install]
WantedBy=timers.target
```
`sudo systemctl enable --now unigo-backup.timer`; список запусков: `systemctl list-timers`. Если systemd нет, подойдёт cron: `30 3 * * * cd /srv/unigo && venv/bin/python manage.py telegram_backup`. Команда `--no-send` делает только локальную копию.

**Формат копии: sqlite3 или нет?** Из PostgreSQL делать sqlite3-копию **не оправдано**: схема и типы Postgres (индексы, ограничения, последовательности) в SQLite переносятся с потерями, нужен собственный конвертер, который сам может сломаться, а файл получается больше и медленнее. Лучший вариант — родной `pg_dump -Fc`: он уже сжат, согласован (снимок одной транзакцией), восстанавливается одной командой `pg_restore`. Поэтому:

| База | Формат внутри архива | Как восстановить |
|---|---|---|
| PostgreSQL (прод) | `pg_dump -Fc` (`.dump`); если `pg_dump` не установлен, запасной вариант JSON `dumpdata` | `pg_restore -d unigo --clean файл.dump` (JSON: `loaddata`) |
| SQLite (локально) | файл `.sqlite3` через backup API sqlite (безопасно при записи) | подменить `db.sqlite3` |

На сервере нужен пакет `postgresql-client` (`pg_dump`), версия не ниже версии сервера. Пароль БД передаётся pg_dump через окружение, а не аргументами.

**Размер и приватность.** Лимит Bot API на загрузку файла — 50 МБ; архив больше 45 МБ автоматически режется на части `.001`, `.002` (склейка: `cat файл.zip.* > файл.zip`). Для этой БД (сотни КБ, без медиа) это не актуально; `media/` в копию не входит, его копируйте отдельно. Telegram-чаты бота **не имеют сквозного шифрования**, а в копии есть хэши паролей админов и телефоны заявок, поэтому без пароля архив не создаётся и открыть его можно только паролем (7-Zip, WinRAR, Keka; встроенный распаковщик Windows AES-zip не понимает). Храните пароль архива не на этом же сервере и не в том же чате. Telegram-копии не удаляются автоматически, чистите старые сообщения вручную; хранить в чате больше 1-2 недель не стоит. Локальная копия на сервере защищает только от ошибки в данных, но не от потери самого сервера, поэтому копия в Telegram (или другое внешнее хранилище) нужна обязательно. Раз в квартал проверяйте, что архив открывается и восстанавливается.

## 8. Мониторинг ошибок и аналитика

**Sentry** (ошибки сервера, бесплатный тариф). Подключается только если задан `DJANGO_SENTRY_DSN`; в `manage.py test` не запускается. Персональные данные не уходят: `send_default_pii=False`, тело запроса, cookie, пользователь и локальные переменные не отправляются, а заголовки/поля с `phone`, `name`, `token`, `csrf`, `session`, `password` и т.п. и телефоны/e-mail в тексте ошибок заменяются на `[Filtered]` (`src/monitoring.py`). Ошибки в браузере (JS) Sentry не собирает: это потребовало бы открыть CSP для скриптов Sentry.

**Umami** (посещаемость и воронка, без cookie, без баннера согласия). Скрипт подключается в `base.html` только если задан `DJANGO_UMAMI_WEBSITE_ID`, а домен скрипта и приёма событий автоматически добавляется в CSP (`script-src`, `connect-src`). Без ID на сайте нет ни скрипта, ни разрешений в CSP. События (`static/js/analytics.js`, `window.QBTrack`): `cta_click` (место: `price`/`final`/`sticky`), `apply_open`, `lead_success` (только выбранный трек). Имя и телефон в события не попадают. Добавить свою кнопку в воронку: атрибут `data-track-cta="название"`.

### Как создать аккаунты
1. Sentry: sentry.io → Sign up → Create Project → платформа Django → скопировать DSN → `DJANGO_SENTRY_DSN=…` в окружение сервиса → `systemctl restart unigo`. Проверка: временно открыть любой несуществующий внутренний сбой или выполнить `python manage.py shell -c "import sentry_sdk; sentry_sdk.capture_message('test')"`, событие появится в Issues. В Alerts включить письмо о новых ошибках.
2. Umami: cloud.umami.is → Sign up → Websites → Add website (домен unigo.uz) → из Edit скопировать Website ID → `DJANGO_UMAMI_WEBSITE_ID=…` → перезапуск. Открыть сайт и убедиться, что визит виден в Realtime. Воронка: Reports → Funnel, шаги события `cta_click` → `apply_open` → `lead_success`.

## 9. Конвертация уже загруженных картинок (один раз после обновления)

```
python manage.py optimize_images --dry-run      # отчёт: что и насколько уменьшится, ничего не меняет
python manage.py optimize_images                # конвертирует, пути в БД -> .webp, старые файлы остаются
python manage.py optimize_images --delete-old    # то же и удаляет старые файлы
```

Рекомендуется сначала `--dry-run`, потом без флагов, проверить сайт, и только после этого `--delete-old` (старые файлы нужны, если откатываетесь). Команда идемпотентна. Перед массовым запуском сделайте бэкап `media/` и БД. `load_unigo_seed` копирует логотипы из `static/` в исходном формате и прописывает прежние пути, поэтому после повторного seed запустите `optimize_images` снова.

### 7.5. Восстановление БД из копии

```
sudo systemctl stop unigo unigo-bot        # сайт и бот на время восстановления
python manage.py restore_db unigo-db-20261214-033000.zip
sudo systemctl start unigo unigo-bot
```
Команда принимает zip из бота (пароль берёт из `DJANGO_TELEGRAM_BACKUP_PASSWORD`, иначе спросит) либо распакованный файл `.sqlite3`, `.dump` или `.json`. Что она делает: определяет формат по содержимому, проверяет, что он подходит текущей СУБД (копия SQLite не загрузится в PostgreSQL и наоборот), просит набрать `yes` (`--yes` пропускает вопрос), **сохраняет текущую БД в `DJANGO_BACKUP_DIR`** (пока не получится, ничего не заменяет; `--skip-safety-backup` отключает), затем заменяет данные и выполняет `migrate`, если копия старее кода.

- SQLite: проверка `integrity_check` и переноса через backup API sqlite.
- PostgreSQL: `pg_restore --clean --if-exists --single-transaction`: при ошибке база остаётся прежней. Нужен `postgresql-client`; пользователь БД должен иметь право удалять и создавать таблицы.
- JSON (запасной формат без `pg_dump`): `flush` и `loaddata`.

Если что-то пошло не так, откатитесь той же командой на сохранённую перед заменой копию.
