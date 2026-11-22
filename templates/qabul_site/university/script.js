"use strict";
(() => {
  const { el } = Q;
  // University + UniversityTrack + TrackSubject (пример данных)
  const UNI = { slug: "tatu", short: "TATU", name: "Ташкентский университет информационных технологий", city: "📍 Ташкент · основан в 1955",
    desc: "Флагман IT-образования Узбекистана. Партнёрство с Huawei, EPAM и IT Park; более 20 000 студентов.",
    stats: [["20000", "", "студентов"], ["87", "%", "трудоустройство"], ["14", "", "треков"], ["65", "", "лет опыта"]],
    tracks: [
      { id: 1, name: "Программная инженерия", type: "Bachelor", foundation: 0, bachelor: 4, seats: 250, passing: 168.4, emp: 91, salary: 9,
        ach: ["🏆 Победители ICPC Central Asia 2025", "🤝 Стажировки в EPAM и Uzum", "🌍 Двойной диплом с ITMO"],
        subjects: [["math", "Математика", "🧮", 4, 30, 3.1], ["phys", "Физика", "⚛️", 3, 30, 2.1], ["eng", "Английский язык", "🇬🇧", 3, 30, 1.0]] },
      { id: 2, name: "Кибербезопасность", type: "Foundation + Bachelor", foundation: 1, bachelor: 4, seats: 120, passing: 172.0, emp: 94, salary: 11,
        ach: ["🛡 CTF-команда №1 в стране", "🎓 Лаборатория с Kaspersky"],
        subjects: [["math", "Математика", "🧮", 5, 30, 3.1], ["inf", "Информатика", "💻", 4, 30, 2.1], ["eng", "Английский язык", "🇬🇧", 3, 30, 1.0]] },
      { id: 3, name: "Телекоммуникации", type: "Bachelor", foundation: 0, bachelor: 4, seats: 300, passing: 151.2, emp: 82, salary: 7,
        ach: ["📡 Партнёрство с Huawei ICT Academy"],
        subjects: [["math", "Математика", "🧮", 4, 30, 3.1], ["phys", "Физика", "⚛️", 4, 30, 2.1], ["uz", "Родной язык", "📖", 2, 30, 1.0]] }
    ] };
  const $ = id => document.getElementById(id);
  $("crumb").textContent = UNI.short; $("logo").textContent = UNI.short; $("name").textContent = UNI.name;
  $("city").textContent = UNI.city; $("desc").textContent = UNI.desc; document.title = UNI.short + " — Qabul.uz";
  $("heroStats").append(...UNI.stats.map(([n, s, l]) => el("div", { class: "hs" }, el("b", { "data-count": n, "data-suffix": s, text: "0" }), el("span", { text: l }))));

  const want = Number(Q.param("t", /^\d{1,6}$/)) || UNI.tracks[0].id;
  const tabs = $("tracks");
  UNI.tracks.forEach(t => tabs.append(el("button", { class: "tab", role: "tab", "aria-selected": t.id === want, text: t.name, onclick: () => show(t) })));

  function show(t) {
    tabs.querySelectorAll(".tab").forEach(b => b.setAttribute("aria-selected", b.textContent === t.name));
    history.replaceState(null, "", "?u=" + UNI.slug + "&t=" + t.id);
    $("tType").textContent = t.type; $("tName").textContent = t.name;
    const tl = [];
    if (t.foundation) tl.push(el("div", { class: "tl f" }, el("b", { text: t.foundation }), "год Foundation"), el("div", { class: "arrow" }));
    tl.push(el("div", { class: "tl b" }, el("b", { text: t.bachelor }), "года Bachelor"));
    $("timeline").replaceChildren(...tl);
    const st = [[t.seats, "", "мест (квота)", 100], [t.passing, "", "проходной балл", t.passing / 1.89], [t.emp, "%", "трудоустройство", t.emp], [t.salary, " млн", "ср. зарплата / мес", t.salary * 7]];
    $("tStats").replaceChildren(...st.map(([n, s, l, p]) => el("div", { class: "ts" }, el("b", { "data-count": n, "data-suffix": s, text: "0" }), el("span", { text: l }), el("div", { class: "bar" }, el("i", { "data-w": Math.min(100, p) })))));
    $("ach").replaceChildren(...t.ach.map(a => el("li", { text: a })));
    $("subjects").replaceChildren(...t.subjects.map(([slug, n, ic, lvl, q, w], i) =>
      el("a", { class: "card subj reveal in", style: `animation:pop .5s ${i * 80}ms both`, href: `../materials/index.html?s=${slug}&t=${t.id}` },
        el("div", { class: "ic", text: ic, "aria-hidden": "true" }), el("h3", { text: n }),
        el("div", { class: "lvl" }, el("span", { text: "Целевой уровень" }), el("div", { class: "dots", "aria-label": `уровень ${lvl} из 5` }, ...[1,2,3,4,5].map(k => el("i", { class: k <= lvl ? "on" : "" })))),
        el("div", { class: "lvl" }, el("span", { text: `${q} вопросов` }), el("span", { text: `вес ×${w}` })),
        el("span", { class: "go", text: "Материалы →" }))));
    $("examBtn").href = "../test/index.html?t=" + t.id;
    const card = $("track"); card.classList.remove("swap"); void card.offsetWidth; card.classList.add("swap");
    Q.count(card); requestAnimationFrame(() => setTimeout(() => card.querySelectorAll(".bar i").forEach(b => b.style.width = b.dataset.w + "%"), 200));
  }
  show(UNI.tracks.find(t => t.id === want) || UNI.tracks[0]);
})();
