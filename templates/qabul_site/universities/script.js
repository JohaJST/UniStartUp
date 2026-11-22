"use strict";
(() => {
  // Пример данных (University model). В Django замените на JSON из json_script.
  const DATA = [
    { slug: "tatu", name: "TATU", full: "Ташкентский университет информационных технологий", city: "Ташкент", tracks: 14, rating: 4.8, emp: 87, color: "#0F2A5C", desc: "Ведущий IT-вуз страны: программная инженерия, кибербезопасность, телекоммуникации." },
    { slug: "nuu", name: "NUU", full: "Национальный университет Узбекистана", city: "Ташкент", tracks: 22, rating: 4.7, emp: 81, color: "#1E4A9A", desc: "Классический университет с сильными естественно-научными и гуманитарными факультетами." },
    { slug: "wiut", name: "WIUT", full: "Westminster International University in Tashkent", city: "Ташкент", tracks: 9, rating: 4.9, emp: 92, color: "#14B8A6", desc: "Британское образование: бизнес, экономика, право, IT. Обучение на английском." },
    { slug: "inha", name: "IUT", full: "Inha University in Tashkent", city: "Ташкент", tracks: 7, rating: 4.8, emp: 90, color: "#0EA5E9", desc: "Корейская модель обучения: ICE, CSE, логистика. Foundation + бакалавриат." },
    { slug: "samdu", name: "SamDU", full: "Самаркандский государственный университет", city: "Самарканд", tracks: 18, rating: 4.5, emp: 76, color: "#F59E0B", desc: "Один из старейших вузов Центральной Азии с широким выбором направлений." },
    { slug: "buxdu", name: "BuxDU", full: "Бухарский государственный университет", city: "Бухара", tracks: 12, rating: 4.3, emp: 72, color: "#EF4444", desc: "Сильные педагогические, туристические и инженерные программы." },
    { slug: "tdtu", name: "TDTU", full: "Ташкентский государственный технический университет", city: "Ташкент", tracks: 20, rating: 4.6, emp: 84, color: "#334155", desc: "Энергетика, машиностроение, архитектура и горное дело." },
    { slug: "fdu", name: "FarDU", full: "Ферганский государственный университет", city: "Фергана", tracks: 11, rating: 4.2, emp: 70, color: "#8B5CF6", desc: "Региональный центр подготовки педагогов, филологов и экономистов." }
  ];
  const { el } = Q;
  const grid = document.getElementById("grid"), chips = document.getElementById("chips"),
        q = document.getElementById("q"), sort = document.getElementById("sort"),
        count = document.getElementById("count"), empty = document.getElementById("empty");
  let city = "Все";
  const cities = ["Все", ...new Set(DATA.map(u => u.city))];
  cities.forEach(c => chips.append(el("button", { class: "chip", role: "tab", "aria-selected": c === city, text: c,
    onclick: () => { city = c; chips.querySelectorAll(".chip").forEach(b => b.setAttribute("aria-selected", b.textContent === c)); render(); } })));

  const card = (u, i) => {
    const a = el("a", { class: "card uni", href: "../university/index.html?u=" + encodeURIComponent(u.slug), style: `animation-delay:${i * 70}ms` },
      el("div", { class: "uni-top" },
        el("div", { class: "logo", style: `background:${/^#[0-9a-f]{6}$/i.test(u.color) ? u.color : "#0F2A5C"}`, text: u.name.slice(0, 4), "aria-hidden": "true" }),
        el("div", {}, el("h3", { text: u.full }), el("div", { class: "city", text: "📍 " + u.city }))),
      el("p", { class: "desc", text: u.desc }),
      el("div", { class: "stats" },
        el("div", {}, el("b", { text: u.tracks }), el("span", { text: "треков" })),
        el("div", {}, el("b", { text: u.emp + "%" }), el("span", { text: "трудоустр." })),
        el("div", {}, el("b", { text: "★ " + u.rating }), el("span", { text: "рейтинг" }))),
      el("div", { class: "more" }, el("span", { text: "Подробнее" }), el("i", { text: "→", "aria-hidden": "true" })));
    a.addEventListener("pointermove", e => { const r = a.getBoundingClientRect(); a.style.setProperty("--x", e.clientX - r.left + "px"); a.style.setProperty("--y", e.clientY - r.top + "px"); });
    return a;
  };
  function render() {
    const term = q.value.trim().toLowerCase().slice(0, 60);
    let list = DATA.filter(u => (city === "Все" || u.city === city) && (u.full + u.name + u.city).toLowerCase().includes(term));
    const s = sort.value;
    list.sort((a, b) => s === "name" ? a.full.localeCompare(b.full, "ru") : b[s] - a[s]);
    grid.replaceChildren(...list.map(card));
    count.textContent = `Найдено университетов: ${list.length}`;
    empty.hidden = list.length > 0;
  }
  let t; q.addEventListener("input", () => { clearTimeout(t); t = setTimeout(render, 150); });
  sort.addEventListener("change", render);
  render();
})();
