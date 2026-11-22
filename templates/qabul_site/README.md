# Qabul.uz — статические страницы
Откройте `universities/index.html`. Страницы: universities → university → materials → test → result → course.
Каждая папка: index.html, style.css, script.js. Общие: assets/common.css, assets/common.js.
Без навбара — вставляйте блок <body> в {% block content %} вашего base.html.
Безопасность: CSP, вывод данных только через textContent, проверка параметров URL, whitelisting YouTube ID,
sandbox у iframe, honeypot + лимит отправки формы, rel=noopener. В Django добавьте {% csrf_token %} и проверку ответов теста на сервере.
