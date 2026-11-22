"use strict";
(() => {
  const { el } = Q, $ = id => document.getElementById(id);
  const FEATS = [["🎯", "Персональный план", "Диагностика в первый день и маршрут под ваш целевой вуз."], ["👩‍🏫", "Живые занятия", "Группы до 12 человек, 3 раза в неделю, офлайн и онлайн."], ["📝", "Тесты как на DTM", "Еженедельные пробные экзамены с разбором ошибок."], ["📊", "Трекинг прогресса", "Родители и ученик видят рост баллов в личном кабинете."], ["💬", "Поддержка 24/7", "Наставник в Telegram отвечает на вопросы по задачам."], ["🛡", "Гарантия", "Не прошли на бюджет — повторный курс бесплатно."]];
  const PROG = [["Месяц 1–2 · Фундамент", "Диагностика, повторение школьной программы, базовые формулы и методы решения."], ["Месяц 3–4 · Углубление", "Сложные темы DTM, стратегии решения на время, работа над слабыми местами."], ["Месяц 5 · Тренировка", "Полные пробные экзамены каждую неделю, разбор типовых ловушек и штрафа −0.25."], ["Месяц 6 · Финиш", "Психологическая подготовка, тайм-менеджмент, финальные симуляции."]];
  const REV = [["Азиз Рахимов", "TATU, Программная инженерия", "Поднял математику с 14 до 27 верных ответов. Пробные тесты — лучшее, что было."], ["Мадина Юсупова", "WIUT, Business", "Наставник объяснял английскую грамматику так, что всё стало понятно с первого раза."], ["Санжар Каримов", "NUU, Физика", "Чёткий план и контроль. Поступил на бюджет с 176 баллами!"], ["Дилноза Алиева", "Inha, ICE", "Понравились мини-группы и поддержка в Telegram даже ночью перед экзаменом."]];
  const PLANS = [["Старт", "890 000", null, ["1 предмет", "8 занятий в месяц", "Пробные тесты"], false], ["Оптимум", "1 200 000", "1 500 000", ["3 предмета", "12 занятий в месяц", "Персональный наставник", "Гарантия результата"], true], ["Онлайн", "590 000", null, ["Записи уроков", "Тесты и разборы", "Чат с наставником"], false]];
  $("feats").append(...FEATS.map(([i, t, d], k) => el("div", { class: "card feat reveal", "data-d": k * 80 }, el("div", { class: "i", text: i, "aria-hidden": "true" }), el("h3", { text: t }), el("p", { text: d }))));
  $("acc").append(...PROG.map(([t, d], i) => { const x = el("details", { class: "reveal" }, el("summary", { text: t }), el("div", { class: "body", text: d })); if (!i) x.open = true; return x; }));
  const sl = $("slider");
  sl.append(...REV.map(([n, u, q]) => el("article", { class: "card rev" }, el("div", { class: "stars", text: "★★★★★", "aria-label": "5 из 5" }), el("q", { text: q }), el("div", { class: "who" }, el("div", { class: "av", text: n[0] }), el("div", {}, el("b", { text: n }), el("small", { text: u }))))));
  const dots = REV.map((_, i) => el("button", { "aria-label": "Отзыв " + (i + 1), onclick: () => go(i) })); $("dots").append(...dots);
  let cur = 0; const go = i => { cur = (i + REV.length) % REV.length; sl.scrollTo({ left: sl.children[cur].offsetLeft - sl.offsetLeft - 6 }); dots.forEach((d, k) => d.setAttribute("aria-current", k === cur)); };
  go(0); let auto = setInterval(() => go(cur + 1), 4500); sl.addEventListener("pointerenter", () => clearInterval(auto));
  $("plans").append(...PLANS.map(([n, p, o, f, hot], k) => el("div", { class: "card plan reveal" + (hot ? " hot" : ""), "data-d": k * 100 }, hot ? el("span", { class: "tag", text: "Популярный" }) : null, el("h3", { text: n }), o ? el("span", { class: "old", text: o + " so'm" }) : null, el("div", { class: "price" }, p, el("small", { text: " so'm / мес" })), el("ul", {}, ...f.map(x => el("li", { text: x }))), el("a", { class: "btn " + (hot ? "btn-cta" : "btn-ghost"), href: "#apply", text: "Выбрать", onclick: () => { $("planSel").value = n; } }))));
  $("planSel").append(...PLANS.map(([n]) => el("option", { value: n, text: n }))); $("planSel").value = "Оптимум";
  Q.reveal(); Q.count();

  const f = $("form"), ph = f.phone;
  ph.addEventListener("input", () => { let d = ph.value.replace(/\D/g, ""); if (!d.startsWith("998")) d = "998" + d; d = d.slice(0, 12);
    const p = [d.slice(0, 3), d.slice(3, 5), d.slice(5, 8), d.slice(8, 10), d.slice(10, 12)]; ph.value = "+" + p[0] + (p[1] ? " " + p[1] : "") + (p[2] ? " " + p[2] : "") + (p[3] ? "-" + p[3] : "") + (p[4] ? "-" + p[4] : ""); });
  let last = 0;
  f.addEventListener("submit", e => { e.preventDefault(); const err = $("err"); err.textContent = ""; f.querySelectorAll(".bad").forEach(x => x.classList.remove("bad"));
    if (f.website.value) return;                                    // honeypot: бот
    if (Date.now() - last < 30000) { err.textContent = "Подождите немного перед повторной отправкой."; return; }
    const name = f.name.value.trim().replace(/[<>]/g, "");
    if (!/^[\p{L}\s'’-]{2,50}$/u.test(name)) { f.name.classList.add("bad"); err.textContent = "Введите корректное имя."; return; }
    if (!/^\+998 \d{2} \d{3}-\d{2}-\d{2}$/.test(ph.value)) { ph.classList.add("bad"); err.textContent = "Введите номер в формате +998 90 123-45-67."; return; }
    if (!f.agree.checked) { err.textContent = "Нужно согласие на обработку данных."; return; }
    last = Date.now();
    // Django: fetch(f.action, {method:"POST", headers:{"X-CSRFToken": csrftoken}, body:new FormData(f)})
    f.classList.add("ok"); f.replaceChildren(el("div", { class: "big", text: "🎉" }), el("h3", { text: `Спасибо, ${name}!` }), el("p", { text: "Мы перезвоним вам в ближайшее время." }));
  });
})();
