"use strict";
(() => {
  const { el } = Q;
  // SubjectMaterial: language, youtube_id, pdf_url, instruction, avg_completion_time
  const SUBJECT = { slug: "math", name: { uz: "Matematika", ru: "Математика", en: "Mathematics" }, icon: "🧮", level: 4,
    time: { uz: "18 soat", ru: "18 часов", en: "18 hours" },
    guide: { uz: ["Videoni ko'ring", "PDF konspektni o'qing", "Mashqlarni bajaring", "Darsni belgilang"],
             ru: ["Посмотрите видео", "Прочитайте PDF-конспект", "Решите упражнения", "Отметьте урок пройденным"],
             en: ["Watch the video", "Read the PDF notes", "Solve the exercises", "Mark lesson as done"] },
    lessons: {
      uz: [["Algebra asoslari", "WUvTyaaNkzM", 42], ["Funksiyalar", "WUvTyaaNkzM", 55], ["Trigonometriya", "WUvTyaaNkzM", 61], ["Geometriya", "WUvTyaaNkzM", 48]],
      ru: [["Основы алгебры", "WUvTyaaNkzM", 42], ["Функции и графики", "WUvTyaaNkzM", 55], ["Тригонометрия", "WUvTyaaNkzM", 61], ["Планиметрия", "WUvTyaaNkzM", 48], ["Производная", "WUvTyaaNkzM", 50]],
      en: [["Algebra basics", "WUvTyaaNkzM", 42], ["Functions", "WUvTyaaNkzM", 55], ["Trigonometry", "WUvTyaaNkzM", 61]] } };
  const $ = id => document.getElementById(id);
  const YT = /^[\w-]{11}$/;
  const key = "done:" + SUBJECT.slug;
  let done = new Set(Q.store.get(key) || []);
  let lang = ["uz", "ru", "en"].includes(Q.param("lang")) ? Q.param("lang") : (Q.store.get("lang") || "ru");
  $("ic").textContent = SUBJECT.icon;

  function progress() {
    const all = SUBJECT.lessons[lang].length, n = SUBJECT.lessons[lang].filter((_, i) => done.has(lang + i)).length;
    const p = all ? Math.round(n / all * 100) : 0;
    $("pct").textContent = p + "%"; $("ringFg").style.strokeDashoffset = 327 - 327 * p / 100;
  }
  function render() {
    Q.store.set("lang", lang);
    const tabs = [...$("lang").querySelectorAll("button")], pill = $("lang").querySelector(".pill");
    tabs.forEach(b => { b.setAttribute("aria-selected", b.dataset.l === lang); if (b.dataset.l === lang) { pill.style.left = b.offsetLeft + "px"; pill.style.width = b.offsetWidth + "px"; } });
    $("title").textContent = SUBJECT.name[lang]; $("crumb").textContent = SUBJECT.name[lang];
    $("sub").textContent = `Целевой уровень: ${SUBJECT.level}/5 · ${SUBJECT.lessons[lang].length} уроков`;
    $("time").textContent = SUBJECT.time[lang];
    $("guide").replaceChildren(...SUBJECT.guide[lang].map(g => el("li", { text: g })));
    const list = $("list");
    list.replaceChildren(...SUBJECT.lessons[lang].map(([t, yt, min], i) => {
      const id = lang + i, ok = YT.test(yt);
      const cb = el("input", { type: "checkbox" }); cb.checked = done.has(id);
      const card = el("article", { class: "card lesson reveal in" + (cb.checked ? " is-done" : ""), style: `animation:pop .5s ${i * 70}ms both` },
        el("button", { class: "thumb", "aria-label": "Смотреть: " + t, onclick: () => ok && open(t, yt) },
          ok ? el("img", { src: `https://i.ytimg.com/vi/${yt}/mqdefault.jpg`, alt: "", loading: "lazy" }) : null, el("span", { class: "play", text: "▶" })),
        el("div", {}, el("h4", { text: `${i + 1}. ${t}` }), el("div", { class: "meta" }, el("span", { text: `🎬 ${min} мин` }), el("span", { text: "📄 PDF-конспект" }), el("span", { text: "✏️ 10 задач" }))),
        el("div", { class: "acts" }, el("a", { class: "pdf", href: "#", download: "", text: "⬇ PDF" }), el("label", { class: "done" }, cb, "Пройдено")));
      cb.addEventListener("change", () => { cb.checked ? done.add(id) : done.delete(id); card.classList.toggle("is-done", cb.checked); Q.store.set(key, [...done]); progress(); if (cb.checked) Q.toast("Отлично! Урок отмечен ✅"); });
      return card;
    }));
    list.classList.remove("fade"); void list.offsetWidth; list.classList.add("fade");
    progress();
  }
  function open(t, yt) {
    $("mTitle").textContent = t;
    $("frame").replaceChildren(el("iframe", { src: `https://www.youtube-nocookie.com/embed/${yt}?autoplay=1`, title: t, allow: "autoplay; encrypted-media", allowfullscreen: "", sandbox: "allow-scripts allow-same-origin allow-presentation", referrerpolicy: "strict-origin" }));
    $("modal").hidden = false; $("close").focus();
  }
  const close = () => { $("modal").hidden = true; $("frame").replaceChildren(); };
  $("close").addEventListener("click", close);
  $("modal").addEventListener("click", e => e.target.id === "modal" && close());
  document.addEventListener("keydown", e => e.key === "Escape" && close());
  $("lang").addEventListener("click", e => { const b = e.target.closest("button"); if (b) { lang = b.dataset.l; render(); } });
  addEventListener("resize", () => render());
  render();
})();
