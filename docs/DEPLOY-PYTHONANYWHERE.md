# Бета-версия на бесплатном PythonAnywhere (SQLite) и перенос в PostgreSQL

Это проверочный деплой: сайт открывается по адресу `https://<логин>.pythonanywhere.com`, база SQLite. Боевой сервер (nginx + gunicorn + PostgreSQL) описан в [DEPLOY.md](DEPLOY.md). Всё, что ниже про PythonAnywhere, сверено с официальной документацией на 26.12.2026; хостинг меняет условия бесплатного тарифа, поэтому при расхождении верьте их страницам [help.pythonanywhere.com](https://help.pythonanywhere.com/).

## 0. Что нужно знать про бесплатный тариф

Условия для аккаунтов, созданных после 15.01.2026 (Beginner):

| | Бесплатный аккаунт |
|---|---|
| Сайты | 1 веб-приложение, 1 worker (запросы обрабатываются по одному), только адрес `<логин>.pythonanywhere.com`, HTTPS есть |
| Диск | 512 МБ |
| CPU | 100 секунд в сутки на консоли и задачи (сам сайт в лимит не входит) |
| Scheduled tasks (cron) | **нет** (одна задача осталась только у аккаунтов, созданных до 15.01.2026) |
| Always-on tasks | **нет** |
| MySQL / PostgreSQL | **нет**, SQLite как файл работает |
| SSH | нет |
| Исходящий интернет | только HTTP(S) к [списку разрешённых сайтов](https://www.pythonanywhere.com/whitelist/); `git` с GitHub работает |
| Срок жизни | сайт **останавливается через 1 месяц**, если не продлить (файлы при этом не удаляются) |

Что это значит для UniGo:

- **Telegram-бот работать не будет.** Ему нужен постоянно запущенный процесс (`run_telegram_bot`, это always-on task), а на бесплатном тарифе его нет. Кроме того, `api.telegram.org` не гарантирован в списке разрешённых: на просьбу добавить его сотрудник PythonAnywhere ответил (09.11.2026), что Telegram на бесплатном аккаунте не гарантируется. Поэтому `DJANGO_TELEGRAM_BOT_TOKEN` не задавайте. Заявки смотрите в админке (раздел «Заявки»).
- **Ежедневной копии БД по расписанию нет.** Делайте копию вручную (шаг 9), например перед каждым обновлением и раз в несколько дней.
- **Sentry работает**: `*.ingest.sentry.io` есть в списке разрешённых. Это я проверил по списку на сайте, но на самом аккаунте не пробовал: после включения отправьте тестовое событие (шаг 8).
- **Umami и Google Fonts** грузит браузер посетителя, а не сервер, поэтому ограничение их не касается.
- **Загрузки в `/media/`** отдаёт сам PythonAnywhere через Static files mapping, и добавить заголовок `Content-Security-Policy: sandbox`, как в nginx из DEPLOY.md, там нельзя. Для беты это допустимо, пока файлы загружают только вы (SVG из `/media/` при прямом открытии мог бы выполнить скрипт). Не давайте загружать файлы посторонним.
- Один worker и ограниченный CPU: для проверки хватит, нагрузку и реальных пользователей это не выдержит.

## 1. Аккаунт (делает Амина)

1. Зарегистрируйтесь на [pythonanywhere.com](https://www.pythonanywhere.com/) (Create a Beginner account), включите 2FA в настройках.
2. Запомните логин: он станет частью адреса. Дальше в тексте `ЛОГИН` — ваш логин.
3. Вкладка **Account → System Image**: на образе `innit` доступны Python 3.12 и 3.13. Django 6 требует Python **3.12 или новее**, поэтому нужен именно `innit` (на старом `haggis` максимум 3.10). Ниже везде Python 3.13.

## 2. Код

Откройте **Consoles → Bash** и склонируйте репозиторий. Если он приватный, понадобится токен GitHub (Settings → Developer settings → Fine-grained token, только чтение этого репозитория), токен используйте как пароль:

```bash
cd ~
git clone https://github.com/JohaJST/UniStartUp.git
cd UniStartUp
git checkout main        # для проверки новой ветки: git checkout claude
```

Если клонировать неудобно, можно загрузить zip через вкладку **Files** и распаковать командой `unzip`.

## 3. Виртуальное окружение

```bash
mkvirtualenv unigo --python=python3.13
pip install -r requirements.txt
```

Установка идёт несколько минут. `psycopg` в requirements.txt нужен только для PostgreSQL, на PythonAnywhere он просто ставится и не используется. Если консоль закрылась: `workon unigo`.

## 4. Файл `.env`

Настройки читаются из файла `.env` в корне проекта (он в `.gitignore`), его видят и консоль, и сайт, поэтому дублировать переменные в WSGI-файле не нужно. Создайте его в консоли (`nano ~/UniStartUp/.env`) и сразу закройте для чужих: `chmod 600 ~/UniStartUp/.env`.

Ключ сгенерируйте командой `python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"`. Адрес админки придумайте свой, длинный и случайный.

```
DJANGO_SECRET_KEY=<ключ из команды выше, 50+ символов>
DJANGO_ALLOWED_HOSTS=ЛОГИН.pythonanywhere.com
DJANGO_CSRF_TRUSTED_ORIGINS=https://ЛОГИН.pythonanywhere.com
DJANGO_SITE_URL=https://ЛОГИН.pythonanywhere.com
DJANGO_ADMIN_URL=panel-k3x9f2q8w1/
DJANGO_BEHIND_PROXY=1

# SQLite для беты (явное разрешение, DEBUG при этом остаётся выключенным)
DJANGO_ALLOW_SQLITE=1
DJANGO_SQLITE_PATH=/home/ЛОГИН/unigo-data/db.sqlite3

# Копия БД вручную (шаг 9): пароль от 12 символов, храните его не на сервере
DJANGO_TELEGRAM_BACKUP_PASSWORD=<длинный пароль>
DJANGO_BACKUP_DIR=/home/ЛОГИН/unigo-backups

# Необязательно
# DJANGO_SENTRY_DSN=https://...
# DJANGO_UMAMI_WEBSITE_ID=...
```

База лежит вне папки с кодом, чтобы `git pull` и случайные правки её не задели:

```bash
mkdir -p ~/unigo-data ~/unigo-backups && chmod 700 ~/unigo-data ~/unigo-backups
```

`DJANGO_DEBUG` не задавайте: по умолчанию он выключен, и так должно остаться. `DJANGO_HSTS_SECONDS` оставьте по умолчанию (3600): поднимайте до 31536000 только на боевом домене.

## 5. База и статика

Файлов миграций в git нет (см. DEPLOY.md, раздел 2), поэтому порядок такой:

```bash
cd ~/UniStartUp
python manage.py makemigrations
python manage.py migrate
python manage.py createcachetable
python manage.py collectstatic --noinput
python manage.py createsuperuser        # пароль от 12 символов
python manage.py load_unigo_seed        # наполнение: направления, вузы, экзамен и т. д.
python manage.py check --deploy
```

Каждая команда занимает секунды (на тесте `load_unigo_seed` отработал за 2 секунды, проверено локально), так что лимит 100 CPU-секунд в сутки не мешает. В `check --deploy` допустимы только предупреждения про `HSTS_INCLUDE_SUBDOMAINS` и `HSTS_PRELOAD`.

**Не удаляйте** файлы в `core/migrations/` и `tgbot/migrations/` на сервере: без них не получится правильно перенести данные (шаг 11).

## 6. Веб-приложение

1. Вкладка **Web → Add a new web app** → Next → **Manual configuration** (не «Django») → **Python 3.13**.
2. Раздел **Virtualenv**: впишите `unigo` (превратится в `/home/ЛОГИН/.virtualenvs/unigo`).
3. Раздел **Code**: Source code и Working directory — `/home/ЛОГИН/UniStartUp`.
4. Откройте **WSGI configuration file** (путь вида `/var/www/ЛОГИН_pythonanywhere_com_wsgi.py`), удалите всё содержимое и вставьте:

   ```python
   import os
   import sys

   path = "/home/ЛОГИН/UniStartUp"
   if path not in sys.path:
       sys.path.insert(0, path)

   os.environ["DJANGO_SETTINGS_MODULE"] = "src.settings"

   from django.core.wsgi import get_wsgi_application
   application = get_wsgi_application()
   ```

   Файл `src/wsgi.py` из проекта PythonAnywhere не использует.
5. Раздел **Static files**, добавьте два соответствия:

   | URL | Directory |
   |---|---|
   | `/static/` | `/home/ЛОГИН/UniStartUp/staticfiles` |
   | `/media/` | `/home/ЛОГИН/UniStartUp/media` |

   Папки `media` может ещё не быть: создайте `mkdir -p ~/UniStartUp/media`.
6. Нажмите зелёную кнопку **Reload**.

## 7. Проверка

1. `https://ЛОГИН.pythonanywhere.com/` открывается и ведёт на `/uz/`, переключение uz/ru/en работает, стили и картинки на месте.
2. `https://ЛОГИН.pythonanywhere.com/admin/` даёт 404, админка открывается на вашем `DJANGO_ADMIN_URL` и пускает суперпользователя.
3. Пробный экзамен и результат открываются. Заявка с формы prep-курса появляется в админке в разделе «Заявки».
4. Если страница уходит в бесконечные редиректы (`ERR_TOO_MANY_REDIRECTS`), а вход в админку пишет «CSRF verification failed», значит прокси PythonAnywhere не передаёт `X-Forwarded-Proto` так, как ждёт `DJANGO_BEHIND_PROXY=1`. Это я не мог проверить без реального аккаунта. Что делать: в `.env` поставьте `DJANGO_SSL_REDIRECT=0`, Reload, и включите переключатель **Force HTTPS** на вкладке Web (редирект тогда делает сам PythonAnywhere). Напишите нам, и мы поправим настройки в коде.
5. Ошибки смотрите на вкладке Web в разделе Log files (`error log`).

## 8. Sentry (необязательно)

Задайте `DJANGO_SENTRY_DSN` в `.env`, Reload. Тест из консоли: `python manage.py shell -c "import sentry_sdk; sentry_sdk.capture_message('test'); sentry_sdk.flush()"` и проверьте Issues в Sentry. Если событие не пришло, а консоль пишет ошибку про прокси или 403, значит хост не разрешён: тогда оставьте Sentry выключенным, а ошибки смотрите в error log.

## 9. Копия БД вручную

```bash
cd ~/UniStartUp && workon unigo
python manage.py telegram_backup --no-send
```

Команда делает зашифрованный (AES-256) zip в `~/unigo-backups`. Скачайте его на вкладке **Files** (`/home/ЛОГИН/unigo-backups/`) и храните у себя. Папку `media/` тоже скачайте (в консоли `cd ~/UniStartUp && zip -r ~/unigo-backups/media.zip media`, затем скачайте с вкладки Files). Восстановление: `python manage.py restore_db файл.zip` (подробности в DEPLOY.md, раздел 7.5). Проверьте один раз, что архив открывается.

## 10. Ежемесячное продление и обновление

**Продление.** Через месяц сайт остановится. Раз в месяц (лучше раз в 2 недели) зайдите на PythonAnywhere → вкладка **Web** → кнопка **Run until 1 month from today**. Напоминание приходит на почту аккаунта. Ставьте напоминание в календарь: на форуме есть случаи, когда пропуск письма заканчивался потерей данных при удалении аккаунта, поэтому копия из шага 9 обязательна.

**Обновление кода:**

```bash
cd ~/UniStartUp && workon unigo
git pull
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py collectstatic --noinput
```

Затем **Reload** на вкладке Web. Перед обновлением сделайте копию (шаг 9). Если seed менялся, повторите `python manage.py load_unigo_seed` (он идемпотентен и не затирает правки из админки). После повторного seed можно запустить `python manage.py optimize_images` (см. DEPLOY.md, раздел 9).

## 11. Перенос на нормальную платформу (SQLite → PostgreSQL)

Когда будет настоящий сервер, данные переносятся так. Этот сценарий проверен целиком (SQLite в проде → `dumpdata` → PostgreSQL 16 → `loaddata`): после переноса счётчики записей во всех моделях совпали (951 объект: направления, вузы, экзамены, заявка, суперпользователь), вход суперпользователя работает, новые записи создаются с правильными номерами.

**А. На PythonAnywhere (источник):**

```bash
cd ~/UniStartUp && workon unigo
python manage.py telegram_backup --no-send     # страховочная копия
python manage.py dumpdata --natural-foreign --natural-primary \
    --exclude contenttypes --exclude auth.permission \
    --exclude sessions --exclude admin.logentry \
    -o ~/unigo-backups/data.json
cd ~/UniStartUp && zip -r ~/unigo-backups/media.zip media
```

Скачайте `data.json` и `media.zip` на вкладке **Files**. Сессии и журнал действий админки не переносятся (админам придётся войти заново), права и типы контента создаст сам `migrate`.

**Б. На новом сервере (приёмник):**

1. Разверните проект по DEPLOY.md: PostgreSQL, `.env` с `DJANGO_DB_*` (без `DJANGO_ALLOW_SQLITE`), `pip install -r requirements.txt`.
2. Миграции должны совпадать с теми, что были на PythonAnywhere. Самый надёжный способ: поставить **тот же коммит** кода и выполнить `python manage.py makemigrations` (результат одинаков при одинаковых моделях). Если модели с тех пор менялись, сначала перенесите данные на коммите с беты, а обновляйтесь после.
3. Создайте схему, **но не загружайте seed**:

   ```bash
   python manage.py migrate
   python manage.py createcachetable
   ```
4. Загрузите данные:

   ```bash
   python manage.py loaddata data.json
   ```
   Должно быть «Installed N object(s)», без ошибок. Если вы по ошибке запускали `load_unigo_seed` на этой базе, будет конфликт уникальных ключей: пересоздайте базу и повторите шаги 3–4.
5. Распакуйте `media.zip` в `MEDIA_ROOT` нового сервера (пути к картинкам в БД относительные, файлы должны лечь по тем же путям, например `media/universities/logos/...`), проверьте, что у пользователя сервиса есть запись в `media/`.
6. Проверьте: `python manage.py check --deploy`, вход в админку, число записей (в `python manage.py shell` сравните `Model.objects.count()` с беты), картинки и пробный экзамен.
7. Последовательности (счётчики id) PostgreSQL `loaddata` выставляет сам: новая заявка получит следующий номер, а не конфликтный.

Если приёмник вместо PostgreSQL снова SQLite, перенос тот же. Обратный перенос (PostgreSQL → SQLite) делается тем же `dumpdata`/`loaddata`.

## Что не поддерживается на бесплатном PythonAnywhere (итог)

| Функция | Статус на бете |
|---|---|
| Сайт, админка, заявки, пробный экзамен, i18n | работает |
| SQLite | работает |
| Telegram-бот и копия БД в Telegram | нет (нужны always-on и расписание, оба платные; Telegram API не гарантирован) |
| Автокопия по расписанию | нет, копия вручную (шаг 9) |
| Sentry | должен работать (хост в списке разрешённых, на аккаунте не проверено) |
| Umami | работает (скрипт грузит браузер) |
| Свой домен | нет (нужен платный тариф) |
