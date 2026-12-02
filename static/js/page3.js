/**
 * UniPrep — Page 3 Controller (page3.js)
 * Matched to image_9a9d63.png + Preserved .list-header-card
 * Security: strict IIFE, Object.freeze, sanitized query & input, zero innerHTML
 */
(function () {
  'use strict';

  const DB = Object.freeze({
    directions: Object.freeze({
      muhandislik: Object.freeze({
        id: 'muhandislik',
        record_label: 'ID: direction #1',
        name: 'Muhandislik',
        subtitle:
          'Инженерное направление охватывает автоматизацию производства, автомобилестроение, робототехнику и компьютерное проектирование.',
        employment_rate: 58,
        achievements_bullets: Object.freeze([
          '65% выпускников получают офферы в UzAuto Motors, BYD Uzbekistan и Artel еще на 4 курсе.',
          'Ежегодные гранты на обмен в Politecnico di Torino (Италия) и Inha University (Корея).'
        ]),
        tracks: Object.freeze([
          Object.freeze({
            track_id: 101,
            card_title: 'TURIN (TTPU)',
            badge_text: 'Italian Track',
            badge_tone: 'indigo',
            featured: true,
            uni_name: 'Turin (TTPU)',
            track_name: 'Muhandislik (Italian Track)',
            has_prep: true,
            has_foundation: true,
            foundation_years: 1,
            bachelor_years: 3,
            footer_left: 'Есть Prep + Sample',
            footer_tone: 'prep',
            link_tone: 'indigo-link',
            description:
              '1 год Foundation + 3 года Bachelor. Экзамен TIL (Математика и Физика).',
            statistics: 'Квота приема: 400+ мест. Гранты для ТОП 15% абитуриентов по результатам TIL.',
            achievements: '30% студентов проходят обучение и стажировку в Politecnico di Torino (Италия).',
            exam_summary:
              'Экзамен TIL: Математика (18 вопросов), Физика (12 вопросов), Logic & Reading. Штраф: -0.25 балла за ошибку (Random boʻmasin!).',
            subjects: Object.freeze([
              { name: '📐 Matematika', target_level: 'natural ──► trigonometriya', avg_time: '~3 мес' },
              { name: '⚡ Fizika', target_level: 'mexanika ──► termodinamika', avg_time: '~2.5 мес' },
              { name: '🧠 Logic', target_level: 'логический анализ ──► алгоритмы', avg_time: '~1.5 мес' },
              { name: '📖 Reading', target_level: 'A1 ──► B2 Academic', avg_time: '~4 мес' }
            ])
          }),
          Object.freeze({
            track_id: 102,
            card_title: 'INHA (IUT)',
            badge_text: 'SOCIE Track',
            badge_tone: 'cyan',
            featured: false,
            uni_name: 'INHA University',
            track_name: 'SOCIE — Computer & Information Engineering',
            has_prep: false,
            has_foundation: false,
            foundation_years: 0,
            bachelor_years: 4,
            footer_left: 'Внутренний экзамен',
            footer_tone: 'muted',
            link_tone: '',
            description:
              '4 года бакалавриата на английском языке. Корейская программа инжиниринга.',
            statistics: 'Средний проходной порог: Математика 70%+, сертификат IELTS 6.0+.',
            achievements: 'Выпускники работают в Microsoft, Google, EPAM, Uzum и международных IT-компаниях.',
            exam_summary:
              'Внутренний экзамен по математике и физике + подтверждение уровня английского языка.',
            subjects: Object.freeze([
              { name: '📐 Matematika', target_level: 'algebra ──► calculus', avg_time: '~3.5 мес' },
              { name: '⚡ Fizika', target_level: 'mexanika ──► электромагнетизм', avg_time: '~3 мес' },
              { name: '📖 Reading', target_level: 'B1 ──► B2 (IELTS 6.0)', avg_time: '~3 мес' }
            ])
          }),
          Object.freeze({
            track_id: 103,
            card_title: 'TATU (ТУИТ)',
            badge_text: 'Hardware / IT',
            badge_tone: 'purple',
            featured: false,
            uni_name: 'TATU (TUIT)',
            track_name: 'Компьютерный и программный инжиниринг',
            has_prep: false,
            has_foundation: false,
            foundation_years: 0,
            bachelor_years: 4,
            footer_left: 'DTM / Внутренний',
            footer_tone: 'muted',
            link_tone: '',
            description:
              'Компьютерный инжиниринг и робототехнические системы. Грант и контракт.',
            statistics: 'Расширенные квоты на государственный грант и контрактное обучение.',
            achievements: 'Крупнейшее сообщество резидентов IT-Park и инженеров телекоммуникаций.',
            exam_summary: 'Блочный тест DTM: Математика + Физика.',
            subjects: Object.freeze([
              { name: '📐 Matematika', target_level: 'natural ──► стереометрия', avg_time: '~3 мес' },
              { name: '⚡ Fizika', target_level: 'mexanika ──► оптика и атом', avg_time: '~2.5 мес' }
            ])
          })
        ])
      }),

      ad: Object.freeze({
        id: 'ad',
        record_label: 'ID: direction #2',
        name: 'AD (Art & Design)',
        subtitle:
          'Промышленный дизайн, архитектура городской среды, UI/UX и цифровое проектирование.',
        employment_rate: 45,
        achievements_bullets: Object.freeze([
          'Участие студентов в международных выставках дизайна и архитектурных воркшопах.',
          'Выпускники работают в дизайн-студиях, архитектурных бюро и на международных проектах.'
        ]),
        tracks: Object.freeze([
          Object.freeze({
            track_id: 201,
            card_title: 'TURIN (TTPU)',
            badge_text: 'Design Track',
            badge_tone: 'indigo',
            featured: true,
            uni_name: 'Turin (TTPU)',
            track_name: 'Industrial & Architecture Design',
            has_prep: true,
            has_foundation: true,
            foundation_years: 1,
            bachelor_years: 3,
            footer_left: 'Есть Prep + Sample',
            footer_tone: 'prep',
            link_tone: 'indigo-link',
            description:
              '1 год Foundation + 3 года Bachelor. Пространственное мышление, логика и дизайн.',
            statistics: 'Отбор по результатам экзамена TIL-D (логика, геометрия, чтение).',
            achievements: 'Совместные воркшопы с итальянскими студиями промышленного дизайна.',
            exam_summary: 'TIL-D: Logic + Reading + Design History / Geometry (штраф -0.25).',
            subjects: Object.freeze([
              { name: '🧠 Logic', target_level: 'пространственное мышление ──► логика', avg_time: '~2 мес' },
              { name: '📖 Reading', target_level: 'A1 ──► B2', avg_time: '~3 мес' }
            ])
          }),
          Object.freeze({
            track_id: 202,
            card_title: 'WESTMINSTER',
            badge_text: 'Creative Track',
            badge_tone: 'cyan',
            featured: false,
            uni_name: 'Westminster (WIUT)',
            track_name: 'Commercial & Creative Industries',
            has_prep: true,
            has_foundation: true,
            foundation_years: 1,
            bachelor_years: 3,
            footer_left: 'Есть Prep + IELTS',
            footer_tone: 'prep',
            link_tone: '',
            description:
              '1 год Foundation + 3 года Bachelor по британским академическим стандартам.',
            statistics: 'Требования: IELTS 5.5+ и вступительный экзамен по математике.',
            achievements: 'Выпускники возглавляют продуктовые и дизайн-команды в международных компаниях.',
            exam_summary: 'WIUT Math Entrance Exam + IELTS.',
            subjects: Object.freeze([
              { name: '📐 Matematika', target_level: 'algebra ──► статистика', avg_time: '~2.5 мес' },
              { name: '📖 Reading', target_level: 'B1 ──► C1 Academic', avg_time: '~3.5 мес' }
            ])
          })
        ])
      })
    }),

    universities: Object.freeze({
      turin: Object.freeze({
        id: 'turin',
        record_label: 'ID: university #1',
        name: 'Turin Polytechnic (TTPU)',
        subtitle:
          'Технический университет в партнерстве с Politecnico di Torino (Италия): программы Foundation и Bachelor на английском языке.',
        employment_rate: 76,
        achievements_bullets: Object.freeze([
          'Программа 1 год Foundation + 3 года Bachelor по стандартам Politecnico di Torino.',
          'Возможность перевода на старшие курсы в Турин и получения европейского диплома.'
        ]),
        tracks: Object.freeze([
          Object.freeze({
            track_id: 301,
            card_title: 'MUHANDISLIK',
            badge_text: 'Italian Track',
            badge_tone: 'indigo',
            featured: true,
            uni_name: 'Turin (TTPU)',
            track_name: 'Muhandislik (Italian Track)',
            has_prep: true,
            has_foundation: true,
            foundation_years: 1,
            bachelor_years: 3,
            footer_left: 'Есть Prep + Sample',
            footer_tone: 'prep',
            link_tone: 'indigo-link',
            description:
              '1 год Foundation + 3 года Bachelor. Экзамен TIL (Математика и Физика).',
            statistics: 'Порог 40%+ по TIL открывает прямой переход на 2-й курс бакалавриата.',
            achievements: '58–76% выпускников трудоустраиваются в высокотехнологичном секторе.',
            exam_summary:
              'Формат TIL: Математика (18), Физика (12), Logic & Reading. Штраф: -0.25 балла.',
            subjects: Object.freeze([
              { name: '📐 Matematika', target_level: 'natural ──► trigonometriya', avg_time: '~3 мес' },
              { name: '⚡ Fizika', target_level: 'mexanika ──► termodinamika', avg_time: '~2.5 мес' },
              { name: '🧠 Logic', target_level: 'логика ──► комбинаторика', avg_time: '~1.5 мес' },
              { name: '📖 Reading', target_level: 'A1 ──► B2', avg_time: '~4 мес' }
            ])
          }),
          Object.freeze({
            track_id: 302,
            card_title: 'INDUSTRIAL DESIGN',
            badge_text: 'TIL-D Track',
            badge_tone: 'cyan',
            featured: false,
            uni_name: 'Turin (TTPU)',
            track_name: 'Industrial & Architecture Design',
            has_prep: true,
            has_foundation: true,
            foundation_years: 1,
            bachelor_years: 3,
            footer_left: 'Есть Prep + Sample',
            footer_tone: 'prep',
            link_tone: '',
            description:
              '1 год Foundation + 3 года Bachelor. Проектирование, графика и логика.',
            statistics: 'Квота: 100 мест на поток.',
            achievements: 'Стажировки в итальянских дизайн-бюро.',
            exam_summary: 'Формат TIL-D / TIL-A (штраф -0.25 за неверный ответ).',
            subjects: Object.freeze([
              { name: '📐 Matematika', target_level: 'геометрия ──► функции', avg_time: '~2.5 мес' },
              { name: '🧠 Logic & Design', target_level: 'пространство ──► архитектура', avg_time: '~2 мес' }
            ])
          })
        ])
      })
    })
  });

  // directions.html передаёт числовые id (?id=1), а DB ключится строками
  const ID_ALIASES = Object.freeze({ '1': 'muhandislik', '2': 'ad' });

  let currentMode = 'direction';
  let currentId = 'muhandislik';
  let currentFilter = 'all';
  let searchQuery = '';

  const CRUMB_LABELS = Object.freeze({
    uz: Object.freeze({ direction: "Yo'nalishlar", university: 'Universitetlar' }),
    ru: Object.freeze({ direction: 'Направления', university: 'Университеты' }),
    en: Object.freeze({ direction: 'Directions', university: 'Universities' })
  });

  function getEntity() {
    const sourceGroup = currentMode === 'university' ? DB.universities : DB.directions;
    return sourceGroup[currentId] || DB.directions.muhandislik;
  }

  function renderBreadcrumb(entity) {
    const modeEl = document.getElementById('crumb-mode');
    const currentEl = document.getElementById('crumb-current');
    if (!modeEl || !currentEl) return;

    const lang = (window.QB && window.QB.getLang('uz')) || 'uz';
    const labels = CRUMB_LABELS[lang] || CRUMB_LABELS.uz;
    const isUniversity = currentMode === 'university';

    modeEl.textContent = isUniversity ? labels.university : labels.direction;

    const url = modeEl.getAttribute(isUniversity ? 'data-url-universities' : 'data-url-directions');
    if (url) modeEl.setAttribute('href', url);

    currentEl.textContent = entity.name;
    currentEl.setAttribute('title', entity.name);
  }

  function sanitizeString(input) {
    if (typeof input !== 'string') return '';
    return input.replace(/[<>'"`\\]/g, '').trim().slice(0, 60);
  }

  function parseUrlParams() {
    const params = new URLSearchParams(window.location.search);
    const modeParam = sanitizeString(params.get('mode') || 'direction');
    const rawIdParam = sanitizeString(params.get('id') || '');
    const idParam = ID_ALIASES[rawIdParam] || rawIdParam;

    if (modeParam === 'university' && Object.prototype.hasOwnProperty.call(DB.universities, idParam)) {
      currentMode = 'university';
      currentId = idParam;
    } else if (modeParam === 'direction' && Object.prototype.hasOwnProperty.call(DB.directions, idParam)) {
      currentMode = 'direction';
      currentId = idParam;
    }
  }

  function animateBadgeRate(targetRate) {
    const badge = document.getElementById('emp-badge');
    if (!badge) return;
    const clamped = Math.max(0, Math.min(100, Number(targetRate) || 0));

    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      badge.textContent = `${clamped}% Ishga kirish`;
      return;
    }

    let current = 0;
    const step = Math.max(1, Math.ceil(clamped / 22));
    const timer = setInterval(() => {
      current += step;
      if (current >= clamped) {
        current = clamped;
        clearInterval(timer);
      }
      badge.textContent = `${current}% Ishga kirish`;
    }, 22);
  }

  function renderPage() {
    const sourceGroup = currentMode === 'university' ? DB.universities : DB.directions;
    const entity = sourceGroup[currentId] || DB.directions.muhandislik;

    renderBreadcrumb(entity);
    // document.getElementById('view-mode-tag').textContent =
    //   currentMode === 'university' ? 'University View' : 'Direction View';

    // document.querySelectorAll('.entity-tab').forEach((tab) => {
    //   const isMatch =
    //     tab.getAttribute('data-mode') === currentMode &&
    //     tab.getAttribute('data-id') === currentId;
    //   tab.classList.toggle('active', isMatch);
    //   tab.setAttribute('aria-selected', isMatch ? 'true' : 'false');
    // });

    animateBadgeRate(entity.employment_rate);
    document.getElementById('entity-id-label').textContent = entity.record_label;
    document.getElementById('entity-title').textContent = entity.name;
    document.getElementById('entity-subtitle').textContent = entity.subtitle;

    const achList = document.getElementById('ach-list');
    achList.replaceChildren();
    entity.achievements_bullets.forEach((bulletText) => {
      const li = document.createElement('li');
      li.className = 'ach-bullet-item';
      li.textContent = bulletText;
      achList.appendChild(li);
    });

    const totalTracks = entity.tracks.length;
    document.getElementById('list-heading').textContent =
      currentMode === 'university'
        ? `Доступные треки (${totalTracks})`
        : `Qaysi univerlarda bor (Доступно в ${totalTracks} ВУЗах)`;

    document.getElementById('list-hint').textContent =
      currentMode === 'university'
        ? 'Выберите трек для просмотра программы'
        : 'Выберите вуз для просмотра трека';

    renderCardsList(entity.tracks);
  }

  function renderCardsList(tracks) {
    const container = document.getElementById('cards-container');
    const counterEl = document.getElementById('results-counter');
    container.replaceChildren();

    const filtered = tracks.filter((item) => {
      if (currentFilter === 'prep' && !item.has_prep) return false;
      if (currentFilter === 'foundation' && !item.has_foundation) return false;
      if (searchQuery) {
        const hay = `${item.card_title} ${item.badge_text} ${item.description}`.toLowerCase();
        if (!hay.includes(searchQuery.toLowerCase())) return false;
      }
      return true;
    });

    counterEl.textContent = `${filtered.length} ta natija`;

    if (filtered.length === 0) {
      const emptyBox = document.createElement('div');
      emptyBox.className = 'list-header-card';
      emptyBox.textContent = 'По вашему запросу ничего не найдено. Попробуйте сбросить фильтры.';
      container.appendChild(emptyBox);
      return;
    }

    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    filtered.forEach((track, idx) => {
      const card = document.createElement('article');
      card.className = track.featured ? 'uni-bento-card featured-card' : 'uni-bento-card';
      card.style.animationDelay = `${idx * 65}ms`;
      card.setAttribute('tabindex', '0');
      card.setAttribute('role', 'button');

      const spotlight = document.createElement('div');
      spotlight.className = 'card-spotlight';
      spotlight.setAttribute('aria-hidden', 'true');

      const topBox = document.createElement('div');
      topBox.className = 'uni-card-top';

      const headerRow = document.createElement('div');
      headerRow.className = 'uni-card-header';

      const title = document.createElement('h3');
      title.className = 'uni-card-title';
      title.textContent = track.card_title;

      const badge = document.createElement('span');
      badge.className = `track-badge ${track.badge_tone}`;
      badge.textContent = track.badge_text;

      headerRow.appendChild(title);
      headerRow.appendChild(badge);

      const desc = document.createElement('p');
      desc.className = 'uni-card-desc';
      desc.textContent = track.description;

      topBox.appendChild(headerRow);
      topBox.appendChild(desc);

      const footer = document.createElement('div');
      footer.className = 'uni-card-footer';

      const note = document.createElement('span');
      note.className = `uni-footer-note ${track.footer_tone}`;
      note.textContent = track.footer_left;

      const link = document.createElement('span');
      link.className = track.link_tone ? `open-track-link ${track.link_tone}` : 'open-track-link';

      const linkLabel = document.createElement('span');
      linkLabel.textContent = 'Открыть трек';

      const arrowSpan = document.createElement('span');
      arrowSpan.className = 'link-arrow';
      arrowSpan.textContent = '→';

      link.appendChild(linkLabel);
      link.appendChild(arrowSpan);

      footer.appendChild(note);
      footer.appendChild(link);

      card.appendChild(spotlight);
      card.appendChild(topBox);
      card.appendChild(footer);

      if (!reduceMotion) {
        card.addEventListener('mousemove', (e) => {
          const rect = card.getBoundingClientRect();
          card.style.setProperty('--mouse-x', `${e.clientX - rect.left}px`);
          card.style.setProperty('--mouse-y', `${e.clientY - rect.top}px`);
        });
      }

      const openHandler = () => window.location.href = document.getElementById('TrackUrlId').textContent;
      card.addEventListener('click', openHandler);
      card.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          openHandler();
        }
      });

      container.appendChild(card);
    });
  }

  // function openTrackDrawer(track) {
  //   const backdrop = document.getElementById('track-drawer-backdrop');
  //   document.getElementById('drawer-title').textContent = `${track.uni_name} — ${track.track_name}`;
  //   document.getElementById('drawer-foundation').textContent = track.has_foundation
  //     ? `${track.foundation_years} год`
  //     : '0 лет';
  //   document.getElementById('drawer-bachelor').textContent = `${track.bachelor_years} года`;
  //   document.getElementById('drawer-desc').textContent = track.description;
  //   document.getElementById('drawer-stat').textContent = track.statistics;
  //   document.getElementById('drawer-ach').textContent = track.achievements;

  //   const subjectsBox = document.getElementById('drawer-subjects');
  //   subjectsBox.replaceChildren();

  //   track.subjects.forEach((sub) => {
  //     const row = document.createElement('div');
  //     row.className = 'subject-roadmap-item';

  //     const nameSpan = document.createElement('span');
  //     nameSpan.className = 'sub-name';
  //     nameSpan.textContent = sub.name;

  //     const roadSpan = document.createElement('span');
  //     roadSpan.className = 'sub-roadmap';
  //     roadSpan.textContent = sub.target_level;

  //     const timeSpan = document.createElement('span');
  //     timeSpan.className = 'sub-time';
  //     timeSpan.textContent = `⏱ ${sub.avg_time}`;

  //     row.appendChild(nameSpan);
  //     row.appendChild(roadSpan);
  //     row.appendChild(timeSpan);
  //     subjectsBox.appendChild(row);
  //   });

  //   document.getElementById('drawer-exam-box').textContent = `🎯 ${track.exam_summary}`;

  //   backdrop.classList.add('open');
  //   backdrop.setAttribute('aria-hidden', 'false');
  // }

  // function closeTrackDrawer() {
  //   const backdrop = document.getElementById('track-drawer-backdrop');
  //   backdrop.classList.remove('open');
  //   backdrop.setAttribute('aria-hidden', 'true');
  // }

  document.addEventListener('DOMContentLoaded', () => {
    parseUrlParams();
    renderPage();

    // Смена языка в шапке: base.js пишет cookie, затем перерисовываем крошки
    document.querySelectorAll('.lang-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        setTimeout(() => renderBreadcrumb(getEntity()), 0);
      });
    });
    
    // document.querySelectorAll('.entity-tab').forEach((tab) => {
    //   tab.addEventListener('click', () => {
    //     const mode = tab.getAttribute('data-mode');
    //     const id = tab.getAttribute('data-id');
    //     if (mode && id) {
    //       currentMode = mode;
    //       currentId = id;
    //       renderPage();
    //     }
    //   });
    // });

    document.querySelectorAll('.filter-pill').forEach((pill) => {
      pill.addEventListener('click', () => {
        document.querySelectorAll('.filter-pill').forEach((p) => p.classList.remove('active'));
        pill.classList.add('active');
        currentFilter = pill.getAttribute('data-filter') || 'all';
        const sourceGroup = currentMode === 'university' ? DB.universities : DB.directions;
        renderCardsList((sourceGroup[currentId] || DB.directions.muhandislik).tracks);
      });
    });

    const searchInput = document.getElementById('search-input');
    if (searchInput) {
      searchInput.addEventListener('input', (e) => {
        searchQuery = sanitizeString(e.target.value);
        const sourceGroup = currentMode === 'university' ? DB.universities : DB.directions;
        renderCardsList((sourceGroup[currentId] || DB.directions.muhandislik).tracks);
      });
    }

    // document.getElementById('drawer-close').addEventListener('click', closeTrackDrawer);
    // document.getElementById('track-drawer-backdrop').addEventListener('click', (e) => {
      // if (e.target.id === 'track-drawer-backdrop') closeTrackDrawer();
    // });
    // window.addEventListener('keydown', (e) => {
    //   if (e.key === 'Escape') closeTrackDrawer();
    // });
  });
})();
