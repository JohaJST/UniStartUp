# SEO: sitemap, мета-теги, Open Graph

Код: `core/seo.py`, `src/middleware.py` (`RobotsTagMiddleware`), `templates/base.html` (блок мета-тегов), тесты `core/test_seo.py`.

## Адрес сайта

`DJANGO_SITE_URL=https://unigo.uz` (без «/» в конце) — из него строятся sitemap, canonical и `og:url`/`og:image`. Не задан — берётся адрес запроса (за nginx нужны `DJANGO_BEHIND_PROXY=1` и `proxy_set_header Host $host`). В проде задайте обязательно: ссылки в превью Telegram должны быть абсолютными и на основной домен.

## Что отдаёт сайт

| Адрес | Содержимое |
|---|---|
| `/sitemap.xml` | главная, направления, вузы, программы, каталоги, курс, материалы предметов (только где есть материал); `lastmod` из `updated_at` |
| `/robots.txt` | закрыто: `/api/` и четыре служебные страницы (экзамен, результат, выбор языка материалов) во всех языках и без префикса; ссылка на sitemap |

Админка в `robots.txt` **не пишется** (её адрес секретный, см. `DJANGO_ADMIN_URL`); вместо этого заголовок `X-Robots-Tag: noindex, nofollow` ставится на админку, `/api/` и любые ответы с кодом 4xx/5xx (страницы ошибок).

## Мета-теги страницы

Каждая view передаёт в шаблон `seo=seo.page(request, …)`; `base.html` выводит `<title>`, `description`, `canonical`, `robots`, Open Graph (`og:title/description/url/image/type/site_name/locale`) и Twitter Card (`summary_large_image`).

- **Тексты на языке адреса** (`/uz/`, `/ru/`, `/en/`): у страниц с данными из БД — название и описание из modeltranslation (описание очищается от HTML, до 160 символов); если описания нет — шаблон из ключа `seo_*` в `static/i18n/*.json`. У статических страниц — ключи `title_*` и `seo_*_desc`.
- **Картинка**: фон программы/вуза/направления или логотип (кроме SVG, соцсети их не показывают), иначе общая `static/images/og-default.png` (1200×630). Заменить общую картинку = заменить этот файл.
- **canonical**: адрес страницы на её языке (`/ru/directions.html`) без лишних параметров; у детальных страниц сохраняется `?id=N` (материалы: `?subjectId=N`, без `track`). `/index` уходит 301 на главную языка.
- **hreflang**: `<link rel="alternate" hreflang="uz|ru|en">` на все три языка и `x-default` (= узбекская версия, язык по умолчанию); плюс `og:locale` и `og:locale:alternate`. У noindex-страниц альтернатив нет.
- **noindex**: шаги пробного экзамена, выбор языка материалов, материалы предмета без материала.
- Новая страница: добавить `seo=seo.page(…)` в view (без него страница получит `noindex`), новые тексты — ключами во все три JSON. В шаблонах `{% block title %}` больше не нужен (заголовок идёт из `seo.title`), `title_key` остаётся для смены языка без перезагрузки.

## CSP

Новых inline-скриптов нет: мета-теги — обычная разметка. Картинки для превью запрашивает бот соцсети, а не браузер, поэтому `img-src` не затрагивается.

## Адреса языков и hreflang

У каждого языка свой адрес: `/uz/…`, `/ru/…`, `/en/…` (`i18n_patterns`, `prefix_default_language=True`). Код: `core/seo.py` (`alternates`, `localize_path`), `src/middleware.py`, `src/urls.py`.

- `/` → **302** на язык по cookie `qb_lang`, затем `Accept-Language`, иначе `uz`. Старые адреса без языка (`/directions.html?id=3`) → **301** на `/uz/…` (для бота без cookie), запрос сохраняется.
- **sitemap.xml**: каждая страница в трёх языках — три `<url>`, в каждом `xhtml:link` на все языки и `x-default`.
- Без префикса: `/api/…`, `sitemap.xml`, `robots.txt`, админка. Её адрес не может совпадать с кодом языка (проверка в `settings.py`).
- Кэш: страницы с префиксом от cookie не зависят (нет `Vary`, нет `Set-Cookie`), их можно кэшировать на CDN. Редиректы с «/» и старых адресов идут с `Vary: Cookie, Accept-Language` и `no-cache`.
- Новая страница: добавить `path()` в `core/urls.py` → `i18n_urlpatterns`, ссылки только через `{% url %}`.

## После выкладки

Проверить `/sitemap.xml` и `/robots.txt`, переотправить sitemap в Google Search Console / Яндекс.Вебмастер (адреса сменились: теперь `/uz/…`, `/ru/…`, `/en/…`; старые уйдут по 301), проверить отчёт «Международный таргетинг» / hreflang, превью ссылки проверить в Telegram (бот кэширует превью — обновить можно через @WebpageBot).
