/**
 * UniPrep — Page 3 Controller (page3.js)
 * Implements ORM Models: Direction, University, UniversityTrack, TrackSubject, EntranceExam
 * Security features:
 * - Strict IIFE isolation & Object.freeze data store
 * - Sanitized search query input (strips control chars & HTML tags)
 * - 100% DOM API creation (createElement + textContent, zero innerHTML)
 */
(function () {
  'use strict';

  // 1. Immutable ORM Data Store (Reflecting Sketch 1, 2, 3)
  const DB = Object.freeze({
    directions: Object.freeze({
      muhandislik: Object.freeze({
        id: 'muhandislik',
        name: 'Muhandislik',
        subtitle:
          "Mashinasozlik, kompyuter muhandisligi, dasturiy injiniring va sanoat avtomatlashtirish yo'nalishi.",
        employment_rate: 58,
        emp_heading: 'Bitiruvchilarning 58% qismi',
        emp_desc:
          "O'qishni tamomlagandan so'ng 6 oy ichida o'z mutaxassisligi bo'yicha yuqori daromadli muhandislik va IT kompaniyalariga ishga kiradi.",
        general_achievements:
          "Talabalar Politecnico di Torino (Italiya) ikki tomonlama diplom dasturlarida, ICPC dasturlash olimpiadalarida hamda UzAuto, EPAM va xalqaro energetika loyihalarida amaliyot o'tashadi.",
        highlights: Object.freeze([
          '🇮🇹 Dual Degree (Politecnico di Torino)',
          '🏆 ICPC & Robotics Finalists',
          '💼 58% Ishga kirish koʻrsatkichi'
        ]),
        stat_count: '3 univer',
        stat_duration: '1+3 / 4 yil',
        stat_subjects: 'Math • Phys • Logic',
        tracks: Object.freeze([
          Object.freeze({
            track_id: 101,
            uni_code: 'TRN',
            uni_name: 'Turin (TTPU)',
            track_name: 'Muhandislik (Italian Track)',
            has_prep: true,
            has_foundation: true,
            foundation_years: 1,
            bachelor_years: 3,
            description:
              "Politecnico di Torino standarti asosida 1 yil Foundation va 3 yil Bachelor dasturi. Bitiruvchilar Yevropa tan oladigan diplomga ega bo'lishadi.",
            statistics: "Qabul kvotasi: 400+ o'rin. Grant o'rinlari: TOP 15% ball to'plagan abituriyentlar uchun.",
            achievements: 'Talabalarning 30% qismi 3-kursni Italiyaning Turin shahrida davom ettiradi.',
            exam_summary:
              'Imtihon: TIL (Matematika 18 savol, Fizika 12 savol, Logic & Reading). Penalti: -0.25 ball xato javob uchun (Random boʻmasin!).',
            subjects: Object.freeze([
              { name: '📐 Matematika', target_level: 'natural ──► trigonometriya', avg_time: '~3 oy' },
              { name: '⚡ Fizika', target_level: 'mexanika ──► termodinamika', avg_time: '~2.5 oy' },
              { name: '🧠 Logic', target_level: 'mantiqiy tahlil ──► algoritmik', avg_time: '~1.5 oy' },
              { name: '📖 Reading', target_level: 'A1 ──► B2 Academic', avg_time: '~4 oy' }
            ])
          }),
          Object.freeze({
            track_id: 102,
            uni_code: 'INHA',
            uni_name: 'INHA University',
            track_name: 'SOCIE — Computer & Information Engineering',
            has_prep: false,
            has_foundation: false,
            foundation_years: 0,
            bachelor_years: 4,
            description:
              "Janubiy Koreyaning Inha universiteti dasturi asosida 4 yillik intensiv muhandislik va dasturlash ta'limi.",
            statistics: "O'rtacha kirish ko'rsatkichi: Matematika 70%+, IELTS 6.0+.",
            achievements: 'Bitiruvchilar Microsoft, Google, Uzum va BigTech kompaniyalarida faoliyat yuritadi.',
            exam_summary:
              'Imtihon: Ichki Matematika va Fizika yozma/test sinovi + Ingliz tili sertifikati.',
            subjects: Object.freeze([
              { name: '📐 Matematika', target_level: 'algebra ──► calculus (integrallar)', avg_time: '~3.5 oy' },
              { name: '⚡ Fizika', target_level: 'mexanika ──► elektromagnetizm', avg_time: '~3 oy' },
              { name: '📖 Reading', target_level: 'B1 ──► B2 (IELTS 6.0)', avg_time: '~3 oy' }
            ])
          }),
          Object.freeze({
            track_id: 103,
            uni_code: 'TATU',
            uni_name: 'TATU (TUIT)',
            track_name: 'Dasturiy va Kompyuter Muhandisligi',
            has_prep: false,
            has_foundation: false,
            foundation_years: 0,
            bachelor_years: 4,
            description:
              "Axborot texnologiyalari, kiberxavfsizlik va telekommunikatsiya muhandisligi bo'yicha tayanch oliygoh.",
            statistics: 'Davlat granti va shartnoma asosida kengaytirilgan qabul kvotalari.',
            achievements: "Respublika miqyosidagi IT-Park rezidentlari va davlat raqamli loyihalarida yetakchi ulush.",
            exam_summary: 'Imtihon: Matematika + Fizika blok test sinovlari.',
            subjects: Object.freeze([
              { name: '📐 Matematika', target_level: 'natural ──► stereometriya', avg_time: '~3 oy' },
              { name: '⚡ Fizika', target_level: 'mexanika ──► optika va atom', avg_time: '~2.5 oy' }
            ])
          })
        ])
      }),

      ad: Object.freeze({
        id: 'ad',
        name: 'AD (Art & Design)',
        subtitle:
          'Sanoat dizayni, arxitektura muhiti dizayni, UI/UX hamda raqamli media-art yoʻnalishi.',
        employment_rate: 45,
        emp_heading: 'Bitiruvchilarning 45% qismi',
        emp_desc:
          "Rasmiy dizayn studiyalari va arxitektura byurolariga joylashadi, qolgan qismi xalqaro freelance bozorida faoliyat yuritadi.",
        general_achievements:
          "Talabalar Milan Design Week ko'rgazmalarida, xalqaro brending tanlovlarida va shaharsozlik loyihalarida g'olib bo'lishgan.",
        highlights: Object.freeze([
          '🎨 Milan & Torino Design Studio',
          '📐 3D CAD & Industrial Prototyping',
          '🌍 45% Rasmiy + Freelance Karyera'
        ]),
        stat_count: '3 uni',
        stat_duration: '1+3 / 4 yil',
        stat_subjects: 'Drawing • Logic • Eng',
        tracks: Object.freeze([
          Object.freeze({
            track_id: 201,
            uni_code: 'TRN',
            uni_name: 'Turin (TTPU)',
            track_name: 'Industrial & Architecture Design',
            has_prep: true,
            has_foundation: true,
            foundation_years: 1,
            bachelor_years: 3,
            description:
              'Avtomobil va sanoat dizayni hamda zamonaviy arxitektura loyihalash (1 yil Foundation + 3 yil Bachelor).',
            statistics: 'Ijodiy va mantiqiy test (TIL-D) asosida saralash.',
            achievements: 'Pininfarina va Italdesign studiyalari bilan hamkorlikdagi seminarlar.',
            exam_summary: 'Imtihon: Logic + Reading + Design History / Geometry (0.25 penalti).',
            subjects: Object.freeze([
              { name: '🧠 Logic', target_level: 'fazoviy tasavvur ──► mantiq', avg_time: '~2 oy' },
              { name: '📖 Reading', target_level: 'A1 ──► B2', avg_time: '~3 oy' }
            ])
          }),
          Object.freeze({
            track_id: 202,
            uni_code: 'WEST',
            uni_name: 'Westminster (WIUT)',
            track_name: 'Commercial Law & Creative Industries',
            has_prep: true,
            has_foundation: true,
            foundation_years: 1,
            bachelor_years: 3,
            description:
              'Britaniya taʼlim standarti (CIFS Foundation + 3 yil Bachelor) asosida kreativ va biznes boshqaruvi.',
            statistics: 'IELTS 5.5+ va ichki matematika/ingliz tili imtihoni.',
            achievements: 'Xalqaro kompaniyalarda marketing va product-design yetakchilari.',
            exam_summary: 'Imtihon: WIUT Math Entrance Exam + IELTS.',
            subjects: Object.freeze([
              { name: '📐 Matematika', target_level: 'algebra ──► statistika', avg_time: '~2.5 oy' },
              { name: '📖 Reading', target_level: 'B1 ──► C1 Academic', avg_time: '~3.5 oy' }
            ])
          }),
          Object.freeze({
            track_id: 203,
            uni_code: 'BEN',
            uni_name: 'Benkov / Milliy Dizayn',
            track_name: 'Grafik va Sanoat Dizayni',
            has_prep: false,
            has_foundation: false,
            foundation_years: 0,
            bachelor_years: 4,
            description: 'Amaliy sanʼat, kompozitsiya va raqamli dizayn bakalavriati.',
            statistics: 'Ijodiy imtihon + test sinovlari.',
            achievements: 'Respublika koʻrgazmalari va dizayn festivallari sovrindorlari.',
            exam_summary: 'Imtihon: Chizmachilik, Kompozitsiya va Tarix/Ingliz tili.',
            subjects: Object.freeze([
              { name: '🎨 Kompozitsiya', target_level: 'eskiz ──► 3D loyihalash', avg_time: '~3 oy' }
            ])
          })
        ])
      })
    }),

    universities: Object.freeze({
      turin: Object.freeze({
        id: 'turin',
        name: 'Turin Polytechnic (TTPU)',
        subtitle:
          "Italiyaning Politecnico di Torino universiteti bilan hamkorlikdagi muhandislik, IT va arxitektura oliygohi.",
        employment_rate: 76,
        emp_heading: 'Bitiruvchilarning 76% qismi',
        emp_desc:
          "Xalqaro va mahalliy sanoat korxonalarida, IT-Park hamda Yevropa kompaniyalarida faoliyat yuritadi.",
        general_achievements:
          "1 yil Foundation + 3 yil Bachelor tizimi. Eng yuqori ball olgan talabalar Italiyada o'qishni davom ettiradi va ikki davlat diplomini oladi.",
        highlights: Object.freeze([
          '🔥 Maxsus Prep Kurs mavjud',
          '⏳ 1 Foundation + 3 Bachelor',
          '🎯 TIL Exam (0.25 penalti)'
        ]),
        stat_count: '4 yoʻnalish',
        stat_duration: '1 + 3 yil',
        stat_subjects: 'TIL: Math/Phys/Logic',
        tracks: Object.freeze([
          Object.freeze({
            track_id: 301,
            uni_code: 'IT',
            uni_name: 'Muhandislik (Italian Track)',
            track_name: 'Computer & Mechanical Engineering',
            has_prep: true,
            has_foundation: true,
            foundation_years: 1,
            bachelor_years: 3,
            description:
              'Asosiy Italian Track dasturi: 1 yil Foundation va 3 yil Bachelor. Barcha darslar ingliz tilida Yevropa professorlari ishtirokida olib boriladi.',
            statistics: 'TIL imtihonida 40%+ ball shartnoma, 65%+ ball grant imkoniyatini beradi.',
            achievements: 'Bitiruvchilarning 58–76% qismi yuqori texnologik sektorda ishlaydi.',
            exam_summary:
              'TIL Formati: Matematika (18 savol), Fizika (12 savol), Logic va Reading. Penalti: 0.25 ball.',
            subjects: Object.freeze([
              { name: '📐 Matematika', target_level: 'natural ──► trigonometriya', avg_time: '~3 oy' },
              { name: '⚡ Fizika', target_level: 'mexanika ──► termodinamika', avg_time: '~2.5 oy' },
              { name: '🧠 Logic', target_level: 'mantiq ──► kombinatorika', avg_time: '~1.5 oy' },
              { name: '📖 Reading', target_level: 'A1 ──► B2', avg_time: '~4 oy' }
            ])
          }),
          Object.freeze({
            track_id: 302,
            uni_code: 'AD',
            uni_name: 'Industrial Design & Architecture',
            track_name: 'Arxitektura va Sanoat Dizayni',
            has_prep: true,
            has_foundation: true,
            foundation_years: 1,
            bachelor_years: 3,
            description:
              'Shaharsozlik, interyer va avtomobil sanoat dizayni boʻyicha Italiya metodikasi.',
            statistics: 'Kvota: 100 oʻrin.',
            achievements: 'Italiya dizayn byurolarida amaliyot.',
            exam_summary: 'TIL-A / TIL-I imtihon formati (0.25 penalti).',
            subjects: Object.freeze([
              { name: '📐 Matematika', target_level: 'geometriya ──► funksiyalar', avg_time: '~2.5 oy' },
              { name: '🧠 Logic & Design', target_level: 'fazoviy ──► arxitektura', avg_time: '~2 oy' }
            ])
          })
        ])
      })
    })
  });

  // State
  let currentMode = 'direction';
  let currentId = 'muhandislik';
  let currentFilter = 'all';
  let searchQuery = '';

  // 2. Security Helper: Sanitize Input String
  function sanitizeString(input) {
    if (typeof input !== 'string') return '';
    return input.replace(/[<>'"`\]/g, '').trim().slice(0, 60);
  }

  // 3. Parse URL Query Parameters Safely
  function parseUrlParams() {
    const params = new URLSearchParams(window.location.search);
    const modeParam = sanitizeString(params.get('mode') || '');
    const idParam = sanitizeString(params.get('id') || '');

    if (modeParam === 'university' && Object.prototype.hasOwnProperty.call(DB.universities, idParam)) {
      currentMode = 'university';
      currentId = idParam;
    } else if (modeParam === 'direction' && Object.prototype.hasOwnProperty.call(DB.directions, idParam)) {
      currentMode = 'direction';
      currentId = idParam;
    }
  }

  // 4. Animate SVG Radial Gauge & Number Counter
  function animateEmploymentGauge(targetPercent) {
    const circle = document.getElementById('gauge-progress');
    const numberEl = document.getElementById('gauge-number');
    if (!circle || !numberEl) return;

    const circumference = 2 * Math.PI * 50; // r = 50 -> 314.16
    const clamped = Math.max(0, Math.min(100, Number(targetPercent) || 0));
    const offset = circumference - (clamped / 100) * circumference;

    // Color coding by percentage
    circle.style.stroke = clamped >= 55 ? '#34d399' : '#fbbf24';

    requestAnimationFrame(() => {
      circle.style.strokeDashoffset = offset.toFixed(2);
    });

    // Smooth counter animation
    let current = 0;
    const step = Math.max(1, Math.ceil(clamped / 28));
    const timer = setInterval(() => {
      current += step;
      if (current >= clamped) {
        current = clamped;
        clearInterval(timer);
      }
      numberEl.textContent = `${current}%`;
    }, 24);
  }

  // 5. Render Left Panel & Right Cards Safely
  function renderPage() {
    const sourceGroup = currentMode === 'university' ? DB.universities : DB.directions;
    const entity = sourceGroup[currentId] || DB.directions.muhandislik;

    // Update Top Breadcrumbs & Active Switcher Tab
    document.getElementById('crumb-mode').textContent =
      currentMode === 'university' ? 'Universitetlar' : "Yo'nalishlar";
    document.getElementById('crumb-current').textContent = entity.name;

    document.querySelectorAll('.entity-tab').forEach((tab) => {
      const isMatch =
        tab.getAttribute('data-mode') === currentMode &&
        tab.getAttribute('data-id') === currentId;
      tab.classList.toggle('active', isMatch);
      tab.setAttribute('aria-selected', isMatch ? 'true' : 'false');
    });

    // Update Left Sticky Info Panel
    document.getElementById('entity-badge').textContent =
      currentMode === 'university' ? 'UNIVERSITY • OLIYGOH' : "DIRECTION • YO'NALISH";
    document.getElementById('entity-title').textContent = entity.name;
    document.getElementById('entity-subtitle').textContent = entity.subtitle;
    document.getElementById('emp-heading').textContent = entity.emp_heading;
    document.getElementById('emp-desc').textContent = entity.emp_desc;
    document.getElementById('ach-text').textContent = entity.general_achievements;

    document.getElementById('stat-count').textContent = entity.stat_count;
    document.getElementById('stat-duration').textContent = entity.stat_duration;
    document.getElementById('stat-subjects').textContent = entity.stat_subjects;

    // Update Achievement Highlight Tags Safely
    const highlightsList = document.getElementById('ach-highlights');
    highlightsList.replaceChildren();
    entity.highlights.forEach((tagText) => {
      const li = document.createElement('li');
      li.className = 'ach-tag-item';
      li.textContent = tagText;
      highlightsList.appendChild(li);
    });

    // Update Right Panel Heading
    document.getElementById('list-heading').textContent =
      currentMode === 'university'
        ? "Mavjud yo'nalishlar va treklar"
        : 'Qaysi univerlarda bor';

    animateEmploymentGauge(entity.employment_rate);
    renderCardsList(entity.tracks);
  }

  // 6. Render Filtered Cards List in Right Panel
  function renderCardsList(tracks) {
    const container = document.getElementById('cards-container');
    const counterEl = document.getElementById('results-counter');
    container.replaceChildren();

    const filtered = tracks.filter((item) => {
      if (currentFilter === 'prep' && !item.has_prep) return false;
      if (currentFilter === 'foundation' && !item.has_foundation) return false;
      if (searchQuery) {
        const hay = `${item.uni_name} ${item.track_name} ${item.description}`.toLowerCase();
        if (!hay.includes(searchQuery.toLowerCase())) return false;
      }
      return true;
    });

    counterEl.textContent = `${filtered.length} ta natija`;

    if (filtered.length === 0) {
      const emptyBox = document.createElement('div');
      emptyBox.className = 'list-header-card';
      emptyBox.textContent = "Qidiruv bo'yicha natija topilmadi. Filtrni tozalab ko'ring.";
      container.appendChild(emptyBox);
      return;
    }

    filtered.forEach((track) => {
      const card = document.createElement('article');
      card.className = 'uni-bento-card';
      card.setAttribute('tabindex', '0');
      card.setAttribute('role', 'button');

      // Top row
      const topRow = document.createElement('div');
      topRow.className = 'uni-card-top';

      const avatar = document.createElement('div');
      avatar.className = 'uni-avatar';
      avatar.textContent = track.uni_code;

      const ribbon = document.createElement('span');
      if (track.has_prep) {
        ribbon.className = 'prep-ribbon';
        ribbon.textContent = '🔥 PREP KURS BOR';
      } else {
        ribbon.className = 'standard-ribbon';
        ribbon.textContent = `${track.bachelor_years} YIL BACHELOR`;
      }

      topRow.appendChild(avatar);
      topRow.appendChild(ribbon);

      // Middle content
      const midBox = document.createElement('div');

      const title = document.createElement('h3');
      title.className = 'uni-card-title';
      title.textContent = track.uni_name;

      const trackLabel = document.createElement('div');
      trackLabel.className = 'uni-track-label';
      trackLabel.textContent = track.track_name;

      const desc = document.createElement('p');
      desc.className = 'uni-card-desc';
      desc.textContent = track.description;

      midBox.appendChild(title);
      midBox.appendChild(trackLabel);
      midBox.appendChild(desc);

      // Meta chips
      const chipsRow = document.createElement('div');
      chipsRow.className = 'uni-meta-chips';

      const chipDuration = document.createElement('span');
      chipDuration.className = 'meta-chip';
      chipDuration.textContent = track.has_foundation
        ? `⏳ ${track.foundation_years} Foundation + ${track.bachelor_years} Bachelor`
        : `⏳ ${track.bachelor_years} yil Bachelor`;

      const chipSubjects = document.createElement('span');
      chipSubjects.className = 'meta-chip';
      chipSubjects.textContent = `📚 ${track.subjects.length} ta kerakli fan`;

      chipsRow.appendChild(chipDuration);
      chipsRow.appendChild(chipSubjects);

      // Footer
      const footer = document.createElement('div');
      footer.className = 'uni-card-footer';

      const ctaText = document.createElement('span');
      ctaText.textContent = 'Trek, Fanlar va TIL formatini ochish';

      const arrow = document.createElement('span');
      arrow.textContent = '→';

      footer.appendChild(ctaText);
      footer.appendChild(arrow);

      card.appendChild(topRow);
      card.appendChild(midBox);
      card.appendChild(chipsRow);
      card.appendChild(footer);

      const openDrawerHandler = () => openTrackDrawer(track);
      card.addEventListener('click', openDrawerHandler);
      card.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          openDrawerHandler();
        }
      });

      container.appendChild(card);
    });
  }

  // 7. Slide-Over Track Drawer Logic (Previews Page 4 UniversityTrack & TrackSubject)
  function openTrackDrawer(track) {
    const backdrop = document.getElementById('track-drawer-backdrop');
    document.getElementById('drawer-title').textContent = `${track.uni_name} — ${track.track_name}`;
    document.getElementById('drawer-foundation').textContent = track.has_foundation
      ? `${track.foundation_years} yil`
      : '0 yil';
    document.getElementById('drawer-bachelor').textContent = `${track.bachelor_years} yil`;
    document.getElementById('drawer-desc').textContent = track.description;
    document.getElementById('drawer-stat').textContent = track.statistics;
    document.getElementById('drawer-ach').textContent = track.achievements;

    const subjectsBox = document.getElementById('drawer-subjects');
    subjectsBox.replaceChildren();

    track.subjects.forEach((sub) => {
      const row = document.createElement('div');
      row.className = 'subject-roadmap-item';

      const nameSpan = document.createElement('span');
      nameSpan.className = 'sub-name';
      nameSpan.textContent = sub.name;

      const roadSpan = document.createElement('span');
      roadSpan.className = 'sub-roadmap';
      roadSpan.textContent = sub.target_level;

      const timeSpan = document.createElement('span');
      timeSpan.className = 'sub-time';
      timeSpan.textContent = `⏱ ${sub.avg_time}`;

      row.appendChild(nameSpan);
      row.appendChild(roadSpan);
      row.appendChild(timeSpan);
      subjectsBox.appendChild(row);
    });

    const examBox = document.getElementById('drawer-exam-box');
    examBox.textContent = `🎯 ${track.exam_summary}`;

    backdrop.classList.add('open');
    backdrop.setAttribute('aria-hidden', 'false');
  }

  function closeTrackDrawer() {
    const backdrop = document.getElementById('track-drawer-backdrop');
    backdrop.classList.remove('open');
    backdrop.setAttribute('aria-hidden', 'true');
  }

  // Initialize Event Listeners
  document.addEventListener('DOMContentLoaded', () => {
    parseUrlParams();
    renderPage();

    // Entity switcher tabs
    document.querySelectorAll('.entity-tab').forEach((tab) => {
      tab.addEventListener('click', () => {
        const mode = tab.getAttribute('data-mode');
        const id = tab.getAttribute('data-id');
        if (mode && id) {
          currentMode = mode;
          currentId = id;
          renderPage();
        }
      });
    });

    // Filter pills
    document.querySelectorAll('.filter-pill').forEach((pill) => {
      pill.addEventListener('click', () => {
        document.querySelectorAll('.filter-pill').forEach((p) => p.classList.remove('active'));
        pill.classList.add('active');
        currentFilter = pill.getAttribute('data-filter') || 'all';
        const sourceGroup = currentMode === 'university' ? DB.universities : DB.directions;
        renderCardsList((sourceGroup[currentId] || DB.directions.muhandislik).tracks);
      });
    });

    // Search input with XSS sanitization
    const searchInput = document.getElementById('search-input');
    if (searchInput) {
      searchInput.addEventListener('input', (e) => {
        searchQuery = sanitizeString(e.target.value);
        const sourceGroup = currentMode === 'university' ? DB.universities : DB.directions;
        renderCardsList((sourceGroup[currentId] || DB.directions.muhandislik).tracks);
      });
    }

    // Drawer close events
    document.getElementById('drawer-close').addEventListener('click', closeTrackDrawer);
    document.getElementById('track-drawer-backdrop').addEventListener('click', (e) => {
      if (e.target.id === 'track-drawer-backdrop') closeTrackDrawer();
    });
    window.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') closeTrackDrawer();
    });
  });
})();
