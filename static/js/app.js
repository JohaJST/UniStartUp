/* ==========================================================================
   {brand} — Unified Relational SQL Data Store, Full i18n (UZ/RU/EN), Security
   Supports ALL 10 pages (index, directions, universities, details, track,
   subject-materials, exam-format, result, prep-course) without omissions.
   ========================================================================== */

'use strict';

// 1. Security Sanitizer (XSS Protection)
function escapeHTML(str) {
  if (str === null || str === undefined) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}

// 2. Complete Multilingual UI Dictionary (UZ / RU / EN) — Pages 1 to 8
const I18N = {
  uz: {
    // Global Navigation
    nav_home: "Bosh sahifa",
    nav_dirs: "Yo'nalishlar",
    nav_unis: "Universitetlar",
    nav_exams: "Imtihonlar",
    nav_course: "Tayyorlov kursi",
    nav_courses_short: "Kurslar",
    nav_about: "Biz haqimizda",
    nav_alumni: "Bitiruvchilar",
    nav_blog: "Blog",
    nav_contact: "Aloqa",
    nav_login: "Kirish",
    nav_register: "Ro'yxatdan o'tish",
    footer_pages: "Sahifalar",
    footer_study: "O'qish",
    footer_results: "Natijalar",

    // Page 1: Start Choice
    p1_title: "Sizga qaysi biri kerak?",
    p1_sub: "Oliy ta'lim sari ilk qadam — to'g'ri tanlovdan boshlanadi.",
    p1_dir_title: "Yo'nalish",
    p1_dir_sub: "Muhandislik, IT, Iqtisodiyot...",
    p1_uni_title: "Universitet",
    p1_uni_sub: "Turin, INHA, TATU, Westminster",
    p1_footer: "{brand} — sizning imkoniyatlaringiz sari.",

    // Page 2a: Directions List
    p2a_title: "Yo'nalishlar",
    p2a_sub: "O'z kelajagingiz sari ilk qadamni biz bilan boshlang",
    p2a_search: "Yo'nalish nomi bo'yicha qidirish...",
    p2a_col_dir: "Yo'nalish",
    p2a_col_uni: "Universitetlar",
    p2a_col_emp: "Ishga kirish",
    p2a_total: "Jami",
    p2a_empty: "Hech narsa topilmadi",

    // Page 2b: Universities List
    p2b_title: "Universitetlar",
    p2b_sub: "Dunyodagi yetakchi universitetlar haqida ma'lumot oling va o'zingiz uchun eng yaxshi imkoniyatni tanlang.",
    p2b_search: "Universitet nomi yoki mamlakatni kiriting...",
    p2b_filter: "Filtrlar",
    btn_more: "Batafsil",

    // Page 3a & 3b: Direction / University Detail
    p3_emp: "ishga kirish",
    p3_unis: "universitet",
    p3_tracks: "dastur",
    p3_ach_title: "Bitiruvchilar yutuqlari",
    p3_ach_sub: "Bizning bitiruvchilarimiz dunyo bo'ylab yetakchi kompaniyalarda muvaffaqiyatli faoliyat olib bormoqda.",
    p3_where_title: "Qaysi universitetlarda bor",
    p3_where_sub: "Tanlangan yo'nalish quyidagi nufuzli universitetlarda mavjud. O'zingizga mos dasturni tanlab, kelajagingiz sari qadam tashlang.",
    p3b_tracks_title: "Universitet yo'nalishlari va dasturlari",

    // Page 4: Track Detail
    p4_about: "Dastur haqida",
    p4_stat: "Qabul statistikasi",
    p4_apps: "ariza",
    p4_seats: "joy",
    p4_uni_ach: "Universitet yutuqlari",
    p4_subjects: "Kerakli fanlar",
    p4_subjects_sub: "Dasturga muvaffaqiyatli kirish uchun quyidagi fanlar bo'yicha tayyorgarlik tavsiya etiladi.",
    p4_goal: "Maqsad:",
    p4_materials: "Materiallar",
    p4_cta_course_t: "Tayyorlov kursi",
    p4_cta_course_d: "Ushbu dasturga kirish uchun kerakli fanlar bo'yicha tizimli tayyorlov kurslarida qatnashing.",
    p4_cta_course_b: "Kurslarni ko'rish",
    p4_cta_exam_t: "Imtihon formati",
    p4_cta_exam_d: "Kirish imtihonlari, fanlar bo'yicha talablar, jarima ballari va namunaviy test bilan tanishing.",
    p4_cta_exam_b: "Batafsil ma'lumot",

    // Page 5: Subject Materials
    p5_avg: "O'rtacha:",
    p5_video_over: "VIDEO MATERIALLAR",
    p5_video_title: "Video darslar playlist",
    p5_open: "Ochish",
    p5_pdf_over: "DARSLIK",
    p5_pdf_title: "Kitob PDF",
    p5_download: "Yuklab olish",
    p5_guide_title: "Yo'riqnoma",
    p5_guide_sub: "Mavzuni samarali o'zlashtirish uchun quyidagi bosqichlar ketma-ketligida harakat qiling.",

    // Page 6: Exam Format & Sample Try
    p6_title_prefix: "Kirish imtihoni:",
    p6_correct: "To'g'ri javob",
    p6_correct_d: "Har bir to'g'ri javob uchun 1.0 ball beriladi.",
    p6_wrong: "Noto'g'ri javob",
    p6_wrong_d: "Har bir noto'g'ri javob uchun 0.25 ball ayiriladi.",
    p6_skip: "O'tkazib yuborilgan",
    p6_skip_d: "Javob belgilanmagan savol uchun ball berilmaydi.",
    p6_table_title: "Fanlar bo'yicha savollar soni",
    p6_col_subj: "Fan",
    p6_col_cnt: "Savollar soni",
    p6_col_share: "Ulushi",
    p6_cta_banner: "Tayyorlov kursiga yozilish",
    p6_check_btn: "Natijani tekshirish",
    p6_prev: "Oldingi",
    p6_next: "Keyingi",

    // Page 7: Result Page
    p7_badge: "Test yakunlandi",
    p7_good: "Yaxshi natija!",
    p7_excellent: "A'lo natija!",
    p7_start: "Boshlanishi yaxshi!",
    p7_sub: "Siz Turin imtihoniga yaqinsiz",
    p7_analysis: "Savollarning tahlili",
    p7_your_ans: "Sizning javobingiz",
    p7_right_ans: "To'g'ri javob",
    p7_retry: "Qayta urinish",

    // Page 8: Prep Course (Exact 08_prep_course.jpg copy)
    p8_overline: "TAYYORLOV KURSI",
    p8_hero_title: "Turin'ga 3 oyda tayyorlaning",
    p8_h1_pre: "Turin'ga",
    p8_h1_hl: "3 oyda",
    p8_h1_post: "tayyorlaning",
    p8_hero_sub: "Turin Politexnika Universiteti va boshqa Italiya oliygohlari uchun muvaffaqiyatli qabul sari ishonchli yo'l.",
    p8_enroll: "Hoziroq yozilish",
    p8_stat1_lbl: "o'quvchilar qabul qilindi",
    p8_stat2_lbl: "bitiruvchi",
    p8_stat3_lbl: "reyting (5 dan)",
    p8_why_over: "NEGA BIZ?",
    p8_why_title: "Sizning muvaffaqiyatingiz — bizning maqsadimiz",
    p8_why1_t: "Tajribali ustozlar",
    p8_why1_d: "Italiyada tahsil olgan va ko'p yillik tajribaga ega mutaxassislar.",
    p8_why2_t: "Haqiqiy imtihon formati",
    p8_why2_d: "Turin imtihonlariga mos dastur va real savollar asosida tayyorgarlik.",
    p8_why3_t: "Haftalik mock testlar",
    p8_why3_d: "Bilimingizni muntazam tekshirib, natijangizni kuzatib boramiz.",
    p8_why4_t: "Shaxsiy kurator",
    p8_why4_d: "Har bir o'quvchiga individual yondashuv va doimiy qo'llab-quvvatlash.",
    p8_prog_over: "DASTUR",
    p8_prog_title: "12 haftalik tayyorlov dasturi",
    p8_prog_sub: "Maqsadli va tizimli yondashuv — natijaga olib boradi.",
    p8_w1: "1–3 hafta",
    p8_w1_t: "Matematika",
    p8_w1_d: "Asosiy mavzular va masalalar yechimi",
    p8_w2: "4–6 hafta",
    p8_w2_t: "Fizika",
    p8_w2_d: "Nazariya + amaliy mashqlar",
    p8_w3: "7–9 hafta",
    p8_w3_t: "Ingliz tili",
    p8_w3_d: "Akademik ingliz tili va imtihon strategiyalari",
    p8_w4: "10–12 hafta",
    p8_w4_t: "Mock testlar",
    p8_w4_d: "To'liq imtihon simulyatsiyasi va tahlil",
    p8_rev_over: "BITIRUVCHILAR FIKRI",
    p8_rev_title: "Ular allaqachon orzulariga yaqinlashdi",
    p8_rev1_q: "«{brand} yordamida imtihonga ishonch bilan kirdim va qabul qilindim. Ustozlar va kuratorim har doim yonimda bo'ldi!»",
    p8_rev2_q: "«Darslar juda tizimli va tushunarli. Mock testlar haqiqiy imtihondagi muhitni his qilishga yordam berdi.»",
    p8_rev3_q: "«{brand} — bu shunchaki kurs emas, bu maqsadingiz sari ishonchli hamroh. Barchaga tavsiya qilaman!»",
    p8_price_over: "NARX",
    p8_price_title: "Investitsiya qilinadigan eng yaxshi kelajak",
    p8_price_sub: "Sifatli ta'lim — katta imkoniyatlar eshigi.",
    p8_popular: "ENG OMMABOP",
    p8_per_month: "so'm / oy",
    p8_chk1: "12 haftalik to'liq dastur",
    p8_chk2: "Barcha o'quv materiallari",
    p8_chk3: "Haftalik mock testlar",
    p8_chk4: "Shaxsiy kurator qo'llab-quvvatlovi",
    p8_btn_signup: "Yozilish",
    p8_cont_over: "BOG'LANISH",
    p8_cont_title: "Savollaringiz bormi? Biz bilan bog'laning!",
    p8_hours: "Har kuni 09:00 – 21:00",
    p8_tg_sub: "Telegram'da yozing",
    p8_addr1: "Toshkent, Uzbekiston",
    p8_addr2: "Kichik Xalqa Yoli, 17",
    p8_footer_tag: "Ta'lim orqali katta imkoniyatlar.",
    p8_rights: "Barcha huquqlar himoyalangan.",
    modal_title: "Tayyorlov kursiga yozilish",
    modal_desc: "Ma'lumotlaringizni qoldiring — kuratorimiz 15 daqiqa ichida siz bilan bog'lanadi.",
    modal_name: "Ismingiz",
    modal_phone: "Telefon raqamingiz",
    modal_cancel: "Bekor qilish",
    modal_submit: "Yuborish",
    toast_sent: "Arizangiz muvaffaqiyatli qabul qilindi! Tez orada bog'lanamiz."
  },
  ru: {
    nav_home: "Главная",
    nav_dirs: "Направления",
    nav_unis: "Университеты",
    nav_exams: "Экзамены",
    nav_course: "Подготовительный курс",
    nav_courses_short: "Курсы",
    nav_about: "О нас",
    nav_alumni: "Выпускники",
    nav_blog: "Блог",
    nav_contact: "Контакты",
    nav_login: "Войти",
    nav_register: "Регистрация",
    footer_pages: "Страницы",
    footer_study: "Обучение",
    footer_results: "Результаты",

    p1_title: "Что вам нужно для старта?",
    p1_sub: "Первый шаг к высшему образованию начинается с правильного выбора.",
    p1_dir_title: "Направление",
    p1_dir_sub: "Инженерия, IT, Архитектура, Экономика...",
    p1_uni_title: "Университет",
    p1_uni_sub: "Turin, INHA, TATU, Westminster",
    p1_footer: "{brand} — навстречу вашим возможностям.",

    p2a_title: "Направления",
    p2a_sub: "Начните первый шаг к своему будущему вместе с нами",
    p2a_search: "Поиск по названию направления...",
    p2a_col_dir: "Направление",
    p2a_col_uni: "Университеты",
    p2a_col_emp: "Трудоустройство",
    p2a_total: "Всего направлений:",
    p2a_empty: "Ничего не найдено",

    p2b_title: "Университеты",
    p2b_sub: "Узнайте о ведущих университетах и выберите лучшую программу для поступления.",
    p2b_search: "Введите название вуза или страну...",
    p2b_filter: "Фильтры",
    btn_more: "Подробнее",

    p3_emp: "трудоустройство",
    p3_unis: "университетов",
    p3_tracks: "программ",
    p3_ach_title: "Достижения выпускников",
    p3_ach_sub: "Наши выпускники успешно работают в ведущих технологических компаниях мира.",
    p3_where_title: "В каких университетах есть",
    p3_where_sub: "Данное направление представлено в следующих престижных вузах.",
    p3b_tracks_title: "Факультеты и программы университета",

    p4_about: "О программе",
    p4_stat: "Статистика приёма",
    p4_apps: "заявок",
    p4_seats: "мест",
    p4_uni_ach: "Достижения программы",
    p4_subjects: "Необходимые предметы",
    p4_subjects_sub: "Для успешного поступления рекомендуется подготовка по следующим дисциплинам.",
    p4_goal: "Цель:",
    p4_materials: "Материалы",
    p4_cta_course_t: "Подготовительный курс",
    p4_cta_course_d: "Проходите системную подготовку по всем профильным предметам трека.",
    p4_cta_course_b: "Смотреть курс",
    p4_cta_exam_t: "Формат экзамена",
    p4_cta_exam_d: "Ознакомьтесь с правилами начисления баллов, штрафами и решите пробный тест.",
    p4_cta_exam_b: "Подробнее об экзамене",

    p5_avg: "В среднем:",
    p5_video_over: "ВИДЕОМАТЕРИАЛЫ",
    p5_video_title: "Плейлист видеоуроков",
    p5_open: "Открыть",
    p5_pdf_over: "УЧЕБНИК",
    p5_pdf_title: "Книга PDF",
    p5_download: "Скачать PDF",
    p5_guide_title: "Пошаговая инструкция",
    p5_guide_sub: "Двигайтесь по шагам для максимально эффективного освоения тем.",

    p6_title_prefix: "Вступительный экзамен:",
    p6_correct: "Правильный ответ",
    p6_correct_d: "За каждый верный ответ начисляется 1.0 балл.",
    p6_wrong: "Неправильный ответ",
    p6_wrong_d: "За каждую ошибку вычитается 0.25 штрафных балла.",
    p6_skip: "Пропущенный вопрос",
    p6_skip_d: "За вопрос без ответа баллы не начисляются и не снимаются.",
    p6_table_title: "Количество вопросов по предметам",
    p6_col_subj: "Предмет",
    p6_col_cnt: "Вопросов",
    p6_col_share: "Доля",
    p6_cta_banner: "Записаться на подготовительный курс",
    p6_check_btn: "Проверить результат",
    p6_prev: "Назад",
    p6_next: "Далее",

    p7_badge: "Тест завершён",
    p7_good: "Хороший результат!",
    p7_excellent: "Отличный результат!",
    p7_start: "Хорошее начало!",
    p7_sub: "Вы близки к проходному баллу в Turin Polytechnic",
    p7_analysis: "Разбор вопросов",
    p7_your_ans: "Ваш ответ",
    p7_right_ans: "Правильный ответ",
    p7_retry: "Пройти заново",

    p8_overline: "ПОДГОТОВИТЕЛЬНЫЙ КУРС",
    p8_hero_title: "Подготовьтесь в Turin за 3 месяца",
    p8_h1_pre: "Подготовьтесь в Turin за",
    p8_h1_hl: "3 месяца",
    p8_h1_post: "",
    p8_hero_sub: "Надёжный путь к поступлению в Туринский политехнический университет и ведущие вузы Италии.",
    p8_enroll: "Записаться сейчас",
    p8_stat1_lbl: "учеников поступили",
    p8_stat2_lbl: "выпускников",
    p8_stat3_lbl: "рейтинг (из 5)",
    p8_why_over: "ПОЧЕМУ МЫ?",
    p8_why_title: "Ваш успех — наша главная цель",
    p8_why1_t: "Опытные преподаватели",
    p8_why1_d: "Специалисты, обучавшиеся в Италии, с многолетним опытом подготовки к TIL.",
    p8_why2_t: "Реальный формат экзамена",
    p8_why2_d: "Программа, адаптированная под экзамены Turin, и разбор реальных задач.",
    p8_why3_t: "Еженедельные mock-тесты",
    p8_why3_d: "Регулярная проверка знаний и отслеживание прогресса по баллам.",
    p8_why4_t: "Личный куратор",
    p8_why4_d: "Индивидуальный подход к каждому ученику и постоянная поддержка.",
    p8_prog_over: "ПРОГРАММА",
    p8_prog_title: "12-недельная программа подготовки",
    p8_prog_sub: "Целенаправленный и системный подход ведёт к результату.",
    p8_w1: "1–3 недели",
    p8_w1_t: "Математика",
    p8_w1_d: "Ключевые темы и решение задач",
    p8_w2: "4–6 недели",
    p8_w2_t: "Физика",
    p8_w2_d: "Теория + практические задания",
    p8_w3: "7–9 недели",
    p8_w3_t: "Английский язык",
    p8_w3_d: "Академический английский и стратегии теста",
    p8_w4: "10–12 недели",
    p8_w4_t: "Mock-тесты",
    p8_w4_d: "Полная симуляция экзамена и разбор",
    p8_rev_over: "ОТЗЫВЫ ВЫПУСКНИКОВ",
    p8_rev_title: "Они уже приблизились к своей мечте",
    p8_rev1_q: "«Благодаря {brand} я уверенно зашла на экзамен и поступила. Преподаватели и куратор всегда были рядом!»",
    p8_rev2_q: "«Занятия очень системные и понятные. Mock-тесты помогли почувствовать атмосферу настоящего экзамена.»",
    p8_rev3_q: "«{brand} — это не просто курс, а надёжный спутник на пути к вашей цели. Рекомендую всем!»",
    p8_price_over: "СТОИМОСТЬ",
    p8_price_title: "Лучшая инвестиция в ваше будущее",
    p8_price_sub: "Качественное образование — дверь к большим возможностям.",
    p8_popular: "САМЫЙ ПОПУЛЯРНЫЙ",
    p8_per_month: "сум / мес",
    p8_chk1: "Полная 12-недельная программа",
    p8_chk2: "Все учебные материалы",
    p8_chk3: "Еженедельные mock-тесты",
    p8_chk4: "Поддержка личного куратора",
    p8_btn_signup: "Записаться",
    p8_cont_over: "КОНТАКТЫ",
    p8_cont_title: "Есть вопросы? Свяжитесь с нами!",
    p8_hours: "Ежедневно 09:00 – 21:00",
    p8_tg_sub: "Напишите в Telegram",
    p8_addr1: "Ташкент, Узбекистан",
    p8_addr2: "Малая Кольцевая Дорога, 17",
    p8_footer_tag: "Большие возможности через образование.",
    p8_rights: "Все права защищены.",
    modal_title: "Запись на подготовительный курс",
    modal_desc: "Оставьте контакты — наш куратор свяжется с вами в течение 15 минут.",
    modal_name: "Ваше имя",
    modal_phone: "Номер телефона",
    modal_cancel: "Отмена",
    modal_submit: "Отправить",
    toast_sent: "Заявка успешно отправлена! Скоро с вами свяжемся."
  },
  en: {
    nav_home: "Home",
    nav_dirs: "Directions",
    nav_unis: "Universities",
    nav_exams: "Exams",
    nav_course: "Prep Course",
    nav_courses_short: "Courses",
    nav_about: "About Us",
    nav_alumni: "Alumni",
    nav_blog: "Blog",
    nav_contact: "Contact",
    nav_login: "Sign In",
    nav_register: "Get Started",
    footer_pages: "Pages",
    footer_study: "Study",
    footer_results: "Results",

    p1_title: "Which path do you need?",
    p1_sub: "The first step toward higher education starts with the right choice.",
    p1_dir_title: "Direction",
    p1_dir_sub: "Engineering, IT, Architecture, Economics...",
    p1_uni_title: "University",
    p1_uni_sub: "Turin, INHA, TATU, Westminster",
    p1_footer: "{brand} — towards your academic opportunities.",

    p2a_title: "Study Directions",
    p2a_sub: "Take the first step toward your future career with us",
    p2a_search: "Search by direction name...",
    p2a_col_dir: "Direction",
    p2a_col_uni: "Universities",
    p2a_col_emp: "Employment Rate",
    p2a_total: "Total directions:",
    p2a_empty: "No matching directions found",

    p2b_title: "Universities",
    p2b_sub: "Explore top international and local universities and choose the best track for you.",
    p2b_search: "Enter university name or country...",
    p2b_filter: "Filters",
    btn_more: "Details",

    p3_emp: "employment",
    p3_unis: "universities",
    p3_tracks: "programs",
    p3_ach_title: "Alumni Achievements",
    p3_ach_sub: "Our graduates build thriving careers at leading global technology companies.",
    p3_where_title: "Available at Universities",
    p3_where_sub: "This direction is offered at the following prestigious universities.",
    p3b_tracks_title: "University Programs & Tracks",

    p4_about: "About the Track",
    p4_stat: "Admission Statistics",
    p4_apps: "applicants",
    p4_seats: "seats",
    p4_uni_ach: "Program Achievements",
    p4_subjects: "Required Subjects",
    p4_subjects_sub: "Recommended subject roadmaps for admission to this university track.",
    p4_goal: "Target:",
    p4_materials: "Materials",
    p4_cta_course_t: "Preparatory Course",
    p4_cta_course_d: "Join structured online & offline prep courses tailored to this track.",
    p4_cta_course_b: "Explore Course",
    p4_cta_exam_t: "Entrance Exam Format",
    p4_cta_exam_d: "Review scoring rules, penalty points, subject weights, and take a Sample Try.",
    p4_cta_exam_b: "Exam Details",

    p5_avg: "Average:",
    p5_video_over: "VIDEO MATERIALS",
    p5_video_title: "Video Lectures Playlist",
    p5_open: "Open Playlist",
    p5_pdf_over: "TEXTBOOK",
    p5_pdf_title: "PDF Study Book",
    p5_download: "Download PDF",
    p5_guide_title: "Study Roadmap",
    p5_guide_sub: "Follow these sequential steps to master the subject effectively.",

    p6_title_prefix: "Entrance Exam:",
    p6_correct: "Correct Answer",
    p6_correct_d: "1.0 point is awarded for every correct answer.",
    p6_wrong: "Incorrect Answer",
    p6_wrong_d: "0.25 penalty points are deducted for wrong answers.",
    p6_skip: "Skipped Question",
    p6_skip_d: "0 points for unanswered questions (no penalty).",
    p6_table_title: "Questions Breakdown by Subject",
    p6_col_subj: "Subject",
    p6_col_cnt: "Questions",
    p6_col_share: "Weight",
    p6_cta_banner: "Enroll in the Preparatory Course",
    p6_check_btn: "Check Result",
    p6_prev: "Previous",
    p6_next: "Next",

    p7_badge: "Test Completed",
    p7_good: "Good Result!",
    p7_excellent: "Excellent Score!",
    p7_start: "Good Start!",
    p7_sub: "You are close to the Turin Polytechnic threshold",
    p7_analysis: "Question Breakdown",
    p7_your_ans: "Your Answer",
    p7_right_ans: "Correct Answer",
    p7_retry: "Try Again",

    p8_overline: "PREPARATORY COURSE",
    p8_hero_title: "Prepare for Turin in 3 Months",
    p8_h1_pre: "Prepare for Turin in",
    p8_h1_hl: "3 months",
    p8_h1_post: "",
    p8_hero_sub: "A proven pathway to admission at Politecnico di Torino and leading Italian technical universities.",
    p8_enroll: "Enroll Now",
    p8_stat1_lbl: "students admitted",
    p8_stat2_lbl: "graduates",
    p8_stat3_lbl: "rating (out of 5)",
    p8_why_over: "WHY US?",
    p8_why_title: "Your success is our mission",
    p8_why1_t: "Experienced Mentors",
    p8_why1_d: "Specialists educated in Italy with years of TIL exam coaching experience.",
    p8_why2_t: "Authentic Exam Format",
    p8_why2_d: "Curriculum aligned with Turin entrance exams and real practice sets.",
    p8_why3_t: "Weekly Mock Tests",
    p8_why3_d: "Track your readiness every week under real penalty-scoring rules.",
    p8_why4_t: "Personal Curator",
    p8_why4_d: "Individual study roadmap and ongoing mentoring for every applicant.",
    p8_prog_over: "CURRICULUM",
    p8_prog_title: "12-Week Preparatory Roadmap",
    p8_prog_sub: "A focused, structured approach that delivers results.",
    p8_w1: "Weeks 1–3",
    p8_w1_t: "Mathematics",
    p8_w1_d: "Core algebra, trigonometry & problem solving",
    p8_w2: "Weeks 4–6",
    p8_w2_t: "Physics",
    p8_w2_d: "Theory fundamentals + timed practice drills",
    p8_w3: "Weeks 7–9",
    p8_w3_t: "English",
    p8_w3_d: "Academic reading & test-taking strategies",
    p8_w4: "Weeks 10–12",
    p8_w4_t: "Mock Exams",
    p8_w4_d: "Full TIL exam simulations & error analysis",
    p8_rev_over: "ALUMNI REVIEWS",
    p8_rev_title: "They already reached their dream university",
    p8_rev1_q: "“With {brand} I entered the exam confident and got admitted. My mentors and curator supported me every step!”",
    p8_rev2_q: "“Very structured and clear lessons. Weekly mock tests prepared me for the exact real exam atmosphere.”",
    p8_rev3_q: "“{brand} is not just a course — it is a reliable partner toward your academic goal. Highly recommended!”",
    p8_price_over: "PRICING",
    p8_price_title: "The best investment in your future",
    p8_price_sub: "Quality education opens doors to global opportunities.",
    p8_popular: "MOST POPULAR",
    p8_per_month: "UZS / mo",
    p8_chk1: "Complete 12-week program",
    p8_chk2: "All PDF & video materials",
    p8_chk3: "Weekly mock exams",
    p8_chk4: "Dedicated personal curator",
    p8_btn_signup: "Enroll Now",
    p8_cont_over: "CONTACT US",
    p8_cont_title: "Have questions? Get in touch with us!",
    p8_hours: "Daily 09:00 – 21:00",
    p8_tg_sub: "Message on Telegram",
    p8_addr1: "Tashkent, Uzbekistan",
    p8_addr2: "Little Ring Road 17",
    p8_footer_tag: "Bigger opportunities through education.",
    p8_rights: "All rights reserved.",
    modal_title: "Enroll in the Prep Course",
    modal_desc: "Leave your details and our curator will reach out within 15 minutes.",
    modal_name: "Your Name",
    modal_phone: "Phone Number",
    modal_cancel: "Cancel",
    modal_submit: "Submit",
    toast_sent: "Application received! Our team will contact you shortly."
  }
};

// 3. SQL Relational Models Mock Database (Preserved for ALL Pages 1–7)
const SQL_DB = {
  directions: [
    {
      id: 1,
      category: "texnik",
      name: { uz: "Muhandislik", ru: "Инженерия (Muhandislik)", en: "Engineering (Muhandislik)" },
      short: { uz: "Texnologiyalar bilan kelajakni yarating", ru: "Создавайте будущее с помощью технологий", en: "Build the future with engineering technologies" },
      description: {
        uz: "Muhandislik yo'nalishi — zamonaviy dunyoni shakllantiradigan texnologiyalar, yechimlar va innovatsiyalarni yaratishga qaratilgan keng imkoniyatlar sohasidir.",
        ru: "Инженерное направление — сфера широких возможностей, направленная на создание технологий, робототехники и промышленных инноваций.",
        en: "Engineering is a high-impact field focused on designing modern technologies, industrial solutions, and hardware-software innovations."
      },
      employment_rate: 58,
      uni_count: 5,
      program_count: 12,
      icon_bg: "#E0F2FE",
      icon_color: "#0284C7",
      icon_type: "cog",
      general_achievements: [
        { stat: "85%", title: "Xalqaro kompaniyalarda ishlamoqda", desc: "Bitiruvchilarimiz Google, Siemens, Samsung va BYD kabi yetakchi kompaniyalarda faoliyat yuritmoqda." },
        { stat: "30+", title: "Xalqaro mukofotlar", desc: "Bitiruvchilarimiz nufuzli xalqaro muhandislik tanlovlari va olimpiadalarda g'olib bo'lishmoqda." },
        { stat: "20+", title: "Startaplar asoschilari", desc: "Bitiruvchilarimiz tomonidan asos solingan texnologik startaplar investorlar e'tirofiga sazovor bo'lmoqda." }
      ]
    },
    {
      id: 2,
      category: "sanat",
      name: { uz: "AD (Arxitektura va dizayn)", ru: "AD (Архитектура и дизайн)", en: "AD (Architecture & Design)" },
      short: { uz: "G'oyalar hayotga tatbiq etiladi", ru: "Воплощение архитектурных идей в жизнь", en: "Transforming spatial & creative ideas into reality" },
      description: {
        uz: "Zamonaviy shaharsozlik, sanoat dizayni va 3D loyihalash ko'nikmalarini xalqaro standartlar asosida o'rganing.",
        ru: "Изучайте современное градостроительство, промышленный дизайн и 3D-проектирование по мировым стандартам.",
        en: "Master urban planning, industrial design, and architectural modeling under international standards."
      },
      employment_rate: 45,
      uni_count: 3,
      program_count: 6,
      icon_bg: "#FFEDD5",
      icon_color: "#EA580C",
      icon_type: "pen",
      general_achievements: [
        { stat: "74%", title: "Arxitektura byurolarida", desc: "Bitiruvchilar Yevropa va Osiyoning yetakchi dizayn studiyalarida loyihalarni boshqarmoqda." },
        { stat: "15+", title: "Urbanistik loyihalar", desc: "Toshkent va xorijiy shaharlarning zamonaviy binolari loyihalarida ishtirok." },
        { stat: "10+", title: "Dizayn ko'rgazmalar", desc: "Milan va Dubay xalqaro dizayn haftaliklarida sovrindor." }
      ]
    },
    {
      id: 3,
      category: "aniq",
      name: { uz: "IT (Axborot texnologiyalari)", ru: "IT (Информационные технологии)", en: "IT (Computer Science & AI)" },
      short: { uz: "Raqamli dunyoni birga quramiz", ru: "Строим цифровой мир и искусственный интеллект", en: "Building the digital world, cloud systems & AI" },
      description: {
        uz: "Dasturiy injiniring, sun'iy intellekt, kiberxavfsizlik va yuqori yuklamali tizimlarni loyihalash yo'nalishi.",
        ru: "Программная инженерия, искусственный интеллект, кибербезопасность и разработка высоконагруженных систем.",
        en: "Software engineering, artificial intelligence, cybersecurity, and full-stack distributed architectures."
      },
      employment_rate: 72,
      uni_count: 6,
      program_count: 15,
      icon_bg: "#D1FAE5",
      icon_color: "#059669",
      icon_type: "code",
      general_achievements: [
        { stat: "91%", title: "IT-kompaniyalarda", desc: "EPAM, Uzum, BigTech va xalqaro remote kompaniyalarda Senior/Middle dasturchilar." },
        { stat: "45+", title: "ICPC va Hackathon", desc: "Xalqaro dasturlash chempionatlari va AI xakatonlari g'oliblari." },
        { stat: "$3M+", title: "Venture investitsiya", desc: "Talabalar yaratgan SaaS va AI loyihalari jalb qilgan investitsiyalar." }
      ]
    },
    {
      id: 4,
      category: "gumanitar",
      name: { uz: "Iqtisodiyot va Moliya", ru: "Экономика и Финансы", en: "Economics & Finance" },
      short: { uz: "Barqaror taraqqiyot sari", ru: "Финансовая аналитика и управление бизнесом", en: "Financial analytics, banking & global markets" },
      description: {
        uz: "Xalqaro moliya, investitsion tahlil, bank ishi va korporativ boshqaruv bo'yicha fundamental ta'lim.",
        ru: "Международные финансы, инвестиционный анализ, банковское дело и корпоративное управление.",
        en: "International finance, quantitative investment analysis, banking, and corporate strategy."
      },
      employment_rate: 51,
      uni_count: 4,
      program_count: 9,
      icon_bg: "#EDE9FE",
      icon_color: "#7C3AED",
      icon_type: "chart",
      general_achievements: [
        { stat: "78%", title: "Bank va FinTech", desc: "Big4 (PwC, Deloitte, EY, KPMG) hamda yirik investitsion banklarda faoliyat." },
        { stat: "25+", title: "CFA sertifikatlari", desc: "Bitiruvchilar xalqaro moliyaviy tahlilchi darajasini muvaffaqiyatli olmoqda." },
        { stat: "18+", title: "Boshqaruv lavozimlari", desc: "Yirik xolding va moliya institutlarida bo'lim rahbarlari." }
      ]
    }
  ],

  universities: [
    {
      id: 1,
      name: "Turin Polytechnic",
      full_name: "Politecnico di Torino (Tashkent)",
      country: { uz: "Italiya", ru: "Италия", en: "Italy" },
      city: { uz: "Turin, Italiya / Toshkent", ru: "Турин, Италия / Ташкент", en: "Turin, Italy / Tashkent" },
      website_url: "https://polito.uz",
      badge_text: "POLITECNICO DI TORINO",
      badge_bg: "#0F2A5C",
      faculties_count: 3,
      directions_count: 4,
      description: {
        uz: "1859-yilda asos solingan nufuzli texnik universitet. Muhandislik, kompyuter injiniringi va arxitektura bo'yicha Yevropada yetakchi oliygoh.",
        ru: "Престижный технический университет, основанный в 1859 году. Лидер в области компьютерной инженерии, машиностроения и архитектуры.",
        en: "Prestigious technical university founded in 1859. A European leader in computer engineering, mechanical design, and innovation."
      }
    },
    {
      id: 2,
      name: "INHA University",
      full_name: "Inha University in Tashkent",
      country: { uz: "Janubiy Koreya", ru: "Южная Корея", en: "South Korea" },
      city: { uz: "Incheon, Janubiy Koreya", ru: "Инчхон, Южная Корея", en: "Incheon, South Korea" },
      website_url: "https://inha.uz",
      badge_text: "INHA 1954",
      badge_bg: "#1D4ED8",
      faculties_count: 2,
      directions_count: 4,
      description: {
        uz: "Koreyaning yetakchi tadqiqot universitetlaridan biri. Global IT ta'lim, dasturiy injiniring va logistika bo'yicha kuchli dasturlar.",
        ru: "Один из ведущих исследовательских вузов Кореи. Глобальное IT-образование и сильное индустриальное партнёрство.",
        en: "One of Korea's premier research universities offering top-tier IT, CSE, and business logistics programs."
      }
    },
    {
      id: 3,
      name: "TATU",
      full_name: "Toshkent axborot texnologiyalari universiteti",
      country: { uz: "O'zbekiston", ru: "Узбекистан", en: "Uzbekistan" },
      city: { uz: "Toshkent, O'zbekiston", ru: "Ташкент, Узбекистан", en: "Tashkent, Uzbekistan" },
      website_url: "https://tuit.uz",
      badge_text: "TATU 1955",
      badge_bg: "#334155",
      faculties_count: 7,
      directions_count: 12,
      description: {
        uz: "Axborot texnologiyalari va telekommunikatsiya sohasida mintaqadagi yetakchi oliy ta'lim muassasasi. Zamonaviy ta'lim va amaliy bilimlar.",
        ru: "Ведущий вуз региона в сфере информационных технологий, кибербезопасности и телекоммуникаций.",
        en: "Leading regional university in information technologies, telecommunications, and software engineering."
      }
    },
    {
      id: 4,
      name: "Westminster (WIUT)",
      full_name: "Westminster International University",
      country: { uz: "Buyuk Britaniya", ru: "Великобритания", en: "United Kingdom" },
      city: { uz: "London, Buyuk Britaniya", ru: "Лондон, Великобритания", en: "London, UK" },
      website_url: "https://wiut.uz",
      badge_text: "WESTMINSTER",
      badge_bg: "#0F172A",
      faculties_count: 4,
      directions_count: 6,
      description: {
        uz: "London markazida joylashgan nufuzli universitet filiali. Biznes, iqtisodiyot, huquq va axborot tizimlari uyg'unligi.",
        ru: "Британские стандарты высшего образования: экономика, финансы, бизнес-информатика и коммерческое право.",
        en: "British higher education excellence combining Business Information Systems, Finance, and Economics."
      }
    },
    {
      id: 5,
      name: "MDIS",
      full_name: "Management Development Institute of Singapore",
      country: { uz: "Singapur", ru: "Сингапур", en: "Singapore" },
      city: { uz: "Singapur / Toshkent", ru: "Сингапур / Ташкент", en: "Singapore / Tashkent" },
      website_url: "https://mdis.uz",
      badge_text: "MDIS 1956",
      badge_bg: "#B91C1C",
      faculties_count: 3,
      directions_count: 5,
      description: {
        uz: "Amaliy ta'limga yo'naltirilgan xalqaro universitet. Global hamkorlik, moliya, menejment va sanoat dizayni.",
        ru: "Международный университет практического образования: менеджмент, финансы и дизайн.",
        en: "Practice-oriented international institute offering accredited UK & Singapore degree tracks."
      }
    },
    {
      id: 6,
      name: "Webster University",
      full_name: "Webster University in Tashkent",
      country: { uz: "AQSh", ru: "США", en: "USA" },
      city: { uz: "Sent-Luis, AQSh", ru: "Сент-Луис, США", en: "St. Louis, USA" },
      website_url: "https://webster.uz",
      badge_text: "WEBSTER",
      badge_bg: "#1E3A8A",
      faculties_count: 4,
      directions_count: 6,
      description: {
        uz: "Global qarashga ega, talabalar uchun keng xalqaro almashinuv imkoniyatlarini yaratadigan Amerika universiteti.",
        ru: "Американский университет с глобальной сетью кампусов: Computer Science, медиа и бизнес-администрирование.",
        en: "American university offering direct US degrees in Computer Science, Economics, and Media Studies."
      }
    }
  ],

  universityTracks: [
    {
      id: 1,
      university_id: 1,
      direction_id: 1,
      track_name: "Italian track (Computer & Mechanical Engineering)",
      short_track: "Italian track",
      foundation_years: 1,
      bachelor_years: 3,
      tags: ["Italian track", "Muhandislik", "Xalqaro diplom"],
      statistics: { applicants: 1200, seats: 300 },
      description: {
        uz: "Turin Polytechnic (Politecnico di Torino) — Italiyadagi yetakchi texnik universitetlardan biri bo'lib, muhandislik, arxitektura va texnologiyalar sohasida yuqori sifatli ta'lim beradi. Ushbu dastur Italian track yo'nalishida olib boriladi va xalqaro talabalar uchun maxsus tayyorlov yili (Foundation) hamda 3 yillik bakalavr bosqichini o'z ichiga oladi.",
        ru: "Politecnico di Torino — один из ведущих технических вузов Италии. Программа Italian track включает 1 год подготовительного курса (Foundation: итальянский/английский язык и профильная математика/физика) и 3 года основного бакалавриата с возможностью обучения в Турине.",
        en: "Politecnico di Torino is Italy's premier engineering school. The Italian Track includes 1 year of Foundation studies followed by a 3-year Bachelor's degree in Computer or Mechanical Engineering."
      },
      achievements: {
        uz: "Yevropaning yetakchi texnik universitetlari qatorida, QS World University Rankings bo'yicha muhandislik TOP-50 taligida.",
        ru: "Входит в ТОП-50 лучших инженерных вузов мира по версии QS World Rankings; диплом признаётся во всём ЕС.",
        en: "Ranked among the Top 50 engineering universities globally by QS; direct dual-campus mobility to Turin, Italy."
      }
    },
    {
      id: 2,
      university_id: 2,
      direction_id: 1,
      track_name: "Computer & Information Engineering (SOCIE)",
      short_track: "Computer Engineering",
      foundation_years: 1,
      bachelor_years: 3,
      tags: ["SOCIE", "Muhandislik", "Xalqaro diplom"],
      statistics: { applicants: 1450, seats: 350 },
      description: {
        uz: "INHA universitetining SOCIE fakulteti Janubiy Koreya o'quv dasturi asosida tizimli muhandislar va dasturchilarni tayyorlaydi.",
        ru: "Факультет SOCIE Университета ИНХА готовит инженеров по южнокорейской программе с углублённым изучением алгоритмов и электроники.",
        en: "INHA's SOCIE track trains hardware and software engineers following the exact curriculum of Inha University in South Korea."
      },
      achievements: {
        uz: "Bitiruvchilarning 88% o'qishni bitirmasdan turib IT va muhandislik kompaniyalaridan ish taklifi oladi.",
        ru: "88% выпускников получают офферы от ведущих IT и инжиниринговых компаний ещё на 4 курсе.",
        en: "88% of graduates secure software and engineering job offers before graduation."
      }
    },
    {
      id: 3,
      university_id: 3,
      direction_id: 1,
      track_name: "Telekommunikatsiya va Kompyuter Injiniringi",
      short_track: "Telekommunikatsiya",
      foundation_years: null,
      bachelor_years: 4,
      tags: ["Telekommunikatsiya", "Muhandislik", "Amaliy ta'lim"],
      statistics: { applicants: 2400, seats: 500 },
      description: {
        uz: "TATU ning asosiy muhandislik dasturi tarmoq texnologiyalari, kiberxavfsizlik va mikroprotsessor tizimlarini qamrab oladi.",
        ru: "Флагманская программа ТАТУ охватывает сетевые технологии, телекоммуникации и микропроцессорные системы.",
        en: "TUIT's core engineering program covers network architecture, embedded systems, and telecommunications."
      },
      achievements: {
        uz: "O'zbekistonning barcha telekom operatorlari va texnoparklari bilan to'g'ridan-to'g'ri amaliyot shartnomalari.",
        ru: "Прямые договоры стажировки со всеми телеком-операторами и IT-парками Узбекистана.",
        en: "Direct internship partnerships with major telecom operators and IT Park residents."
      }
    }
  ],

  subjects: [
    { id: 1, name: { uz: "Matematika", ru: "Математика", en: "Mathematics" }, icon: "calc", bg: "#E0F2FE", color: "#0284C7" },
    { id: 2, name: { uz: "Fizika", ru: "Физика", en: "Physics" }, icon: "atom", bg: "#F3E8FF", color: "#9333EA" },
    { id: 3, name: { uz: "Ingliz tili / Reading", ru: "Английский язык / Reading", en: "English / Reading" }, icon: "lang", bg: "#DCFCE7", color: "#16A34A" },
    { id: 4, name: { uz: "Logika", ru: "Логика и Math Logic", en: "Logic & Reasoning" }, icon: "brain", bg: "#FFE4E6", color: "#E11D48" }
  ],

  trackSubjects: [
    { id: 1, university_track_id: 1, subject_id: 1, target_level: "Natural → Trigonometriya", goal_chip: "Trigonometriya", avg_completion_time: { uz: "~ 3 oy", ru: "~ 3 мес.", en: "~ 3 months" } },
    { id: 2, university_track_id: 1, subject_id: 2, target_level: "Mexanika → Termodinamika", goal_chip: "Termodinamika", avg_completion_time: { uz: "~ 2 oy", ru: "~ 2 мес.", en: "~ 2 months" } },
    { id: 3, university_track_id: 1, subject_id: 3, target_level: "A1 → B2", goal_chip: "B2 Reading", avg_completion_time: { uz: "~ 6 oy", ru: "~ 6 мес.", en: "~ 6 months" } },
    { id: 4, university_track_id: 1, subject_id: 4, target_level: "Bazaviy → Analitik mantiq", goal_chip: "Asosiy ko'nikmalar", avg_completion_time: { uz: "~ 1 oy", ru: "~ 1 мес.", en: "~ 1 month" } }
  ],

  topicMaterials: {
    1: {
      uz: {
        youtube_url: "https://www.youtube.com/results?search_query=trigonometriya+video+darslar+uzbek",
        video_meta: "42 video",
        video_desc: "Trigonometriya, logarifm va planimetriya mavzulari bo'yicha barcha video darslar bir tizimda jamlangan.",
        book_pdf: "https://polito.uz/wp-content/uploads/TIL_Math_Sample.pdf",
        pdf_meta: "12 MB • PDF",
        pdf_desc: "Turin TIL imtihoni uchun tavsiya etilgan Matematika va Trigonometriya masalalar to'plami (PDF formatda).",
        instructions: [
          { title: "Reja bilan tanishing", desc: "Mavzular ketma-ketligi va TIL o'quv maqsadlari bilan tanishib chiqing." },
          { title: "Video darslarni tomosha qiling", desc: "Barcha 42 ta video darsni tartib bo'yicha konspekt qilib ko'rib chiqing." },
          { title: "Kitobni o'qing", desc: "Nazariy bilimlarni va trigonometrik ayniyatlarni mustahkamlash uchun kitobni o'qing." },
          { title: "Mashqlarni bajaring", desc: "Har bir mavzu yakunidagi 30 tadan test mashqlarini vaqtga qarab yeching." },
          { title: "O'zingizni sinab ko'ring", desc: "TIL Sample Try testlari orqali jarima ballarini hisobga olib bilimingizni tekshiring." }
        ]
      },
      ru: {
        youtube_url: "https://www.youtube.com/results?search_query=тригонометрия+полный+курс+математика",
        video_meta: "38 видеоуроков",
        video_desc: "Полный системный видеокурс от натуральных чисел и алгебры до тригонометрических уравнений формата TIL.",
        book_pdf: "https://polito.uz/wp-content/uploads/TIL_Math_Sample.pdf",
        pdf_meta: "14.5 MB • PDF",
        pdf_desc: "Сборник теоретических материалов и задач по математике для поступающих в Politecnico di Torino.",
        instructions: [
          { title: "Изучите учебный план", desc: "Ознакомьтесь со структурой тем от базовой алгебры до тригонометрии." },
          { title: "Просмотрите видеоуроки", desc: "Последовательно изучите плейлист, выписывая ключевые формулы." },
          { title: "Проработайте PDF-учебник", desc: "Разберите доказательства теорем и примеры решения типовых задач." },
          { title: "Решите практические блоки", desc: "Выполните тренировочные сеты задач без использования калькулятора." },
          { title: "Пройдите пробный тест TIL", desc: "Проверьте точность ответов с учётом штрафа -0.25 за ошибку." }
        ]
      },
      en: {
        youtube_url: "https://www.youtube.com/results?search_query=politecnico+di+torino+til+mathematics+prep",
        video_meta: "45 Videos",
        video_desc: "Complete video lecture series covering Algebra, Geometry, Logarithms, and Trigonometry for the TIL-I exam.",
        book_pdf: "https://polito.uz/wp-content/uploads/TIL_Math_Sample.pdf",
        pdf_meta: "11.8 MB • PDF",
        pdf_desc: "Official-style Mathematics & Trigonometry preparation workbook with worked solutions (PDF).",
        instructions: [
          { title: "Review the Syllabus", desc: "Understand the sequence of topics and target TIL exam competencies." },
          { title: "Watch the Video Lectures", desc: "Follow the playlist in order and take structured formula notes." },
          { title: "Read the Textbook", desc: "Study theoretical foundations and trigonometric identities in the PDF." },
          { title: "Solve Practice Problems", desc: "Complete topic drills under timed conditions without a calculator." },
          { title: "Take the Sample Try", desc: "Validate your readiness using the official +1.0 / -0.25 scoring system." }
        ]
      }
    }
  },

  entranceExam: {
    id: 1,
    university_track_id: 1,
    name: "TIL (Test in Laib)",
    desc: {
      uz: "TIL yo'nalishi bo'yicha kirish imtihoni formati, fanlar kesimida savollar soni va baholash tizimi bilan tanishib chiqing.",
      ru: "Ознакомьтесь с форматом вступительного онлайн-теста TIL (Politecnico di Torino), разбивкой вопросов по предметам и системой штрафов.",
      en: "Explore the official TIL (Test in Laib) entrance exam format, subject weights, and penalty scoring rules."
    },
    warning: {
      uz: "Javoblarni tasodifiy belgilamang — noto'g'ri javob uchun 0.25 jarima balli ayiriladi!",
      ru: "Не отмечайте ответы наугад (random bo'masin) — за каждый неверный ответ снимается 0.25 штрафных балла!",
      en: "Do not guess randomly — each incorrect answer incurs a 0.25 point penalty!"
    },
    correct_points: 1.0,
    penalty_points: 0.25,
    skip_points: 0.0,
    rules: [
      { id: 1, subject_name: { uz: "Matematika", ru: "Математика", en: "Mathematics" }, questions_count: 18 },
      { id: 2, subject_name: { uz: "Fizika", ru: "Физика", en: "Physics" }, questions_count: 12 },
      { id: 3, subject_name: { uz: "Logika va Reading", ru: "Логика и Reading", en: "Logic & Reading" }, questions_count: 12 }
    ]
  },

  sampleTest: {
    id: 1,
    entrance_exam_id: 1,
    title: "Sample Try",
    desc: {
      uz: "Imtihon formatini amaliy ravishda sinab ko'ring (savollar darajasi real imtihonga yaqinlashtirilgan).",
      ru: "Проверьте свои силы на практике (сложность вопросов соответствует реальному экзамену TIL).",
      en: "Practice with authentic TIL-level sample questions before the real exam."
    },
    questions: [
      {
        id: 101,
        subject_tag: { uz: "Matematika", ru: "Математика", en: "Mathematics" },
        text: {
          uz: "Agar log₂(x - 3) + log₂(x + 3) = 4 bo'lsa, x ning musbat qiymatini toping.",
          ru: "Если log₂(x - 3) + log₂(x + 3) = 4, найдите допустимое положительное значение x.",
          en: "If log₂(x - 3) + log₂(x + 3) = 4, find the valid positive value of x."
        },
        has_diagram: false,
        explanation: {
          uz: "Aniqlanish sohasi x > 3. log₂((x-3)(x+3)) = 4 ⇒ x² - 9 = 2⁴ = 16 ⇒ x² = 25 ⇒ x = 5.",
          ru: "ОДЗ: x > 3. log₂(x² - 9) = 4 ⇒ x² - 9 = 16 ⇒ x² = 25 ⇒ x = 5.",
          en: "Domain: x > 3. log₂(x² - 9) = 4 ⇒ x² - 9 = 16 ⇒ x² = 25 ⇒ x = 5."
        },
        answers: [
          { id: "a", letter: "A", text: "5", is_correct: true },
          { id: "b", letter: "B", text: "4", is_correct: false },
          { id: "c", letter: "C", text: "√7", is_correct: false },
          { id: "d", letter: "D", text: "±5", is_correct: false }
        ]
      },
      {
        id: 102,
        subject_tag: { uz: "Trigonometriya", ru: "Тригонометрия", en: "Trigonometry" },
        text: {
          uz: "Agar sin x = 0.6 bo'lsa, cos x ni toping (x I chorakda).",
          ru: "Если sin x = 0.6, найдите значение cos x (угол x лежит в I четверти).",
          en: "If sin x = 0.6, find cos x (given x is in the first quadrant)."
        },
        has_diagram: true,
        explanation: {
          uz: "Asosiy trigonometrik ayniyatga ko'ra: cos x = √(1 - sin²x) = √(1 - 0.36) = √0.64 = 0.8 (I chorakda musbat).",
          ru: "По основному тригонометрическому тождеству: cos x = √(1 - 0.6²) = √0.64 = 0.8 (в I четверти косинус положителен).",
          en: "By the Pythagorean identity: cos x = √(1 - 0.36) = √0.64 = 0.8 (positive in Quadrant I)."
        },
        answers: [
          { id: "a", letter: "A", text: "0.4", is_correct: false },
          { id: "b", letter: "B", text: "0.8", is_correct: true },
          { id: "c", letter: "C", text: "0.6", is_correct: false },
          { id: "d", letter: "D", text: "0.36", is_correct: false }
        ]
      },
      {
        id: 103,
        subject_tag: { uz: "Fizika", ru: "Физика", en: "Physics" },
        text: {
          uz: "Massasi 2 kg bo'lgan jism 10 m/s tezlik bilan harakatlanmoqda. Uning kinetik energiyasi necha Joulga teng?",
          ru: "Тело массой 2 кг движется со скоростью 10 м/с. Чему равна его кинетическая энергия (в Дж)?",
          en: "A body of mass 2 kg moves at a velocity of 10 m/s. What is its kinetic energy in Joules?"
        },
        has_diagram: false,
        explanation: {
          uz: "E_k = (m · v²) / 2 = (2 · 10²) / 2 = 100 J.",
          ru: "Кинетическая энергия E_k = (m · v²) / 2 = (2 · 100) / 2 = 100 Дж.",
          en: "Kinetic energy E_k = ½ m v² = ½ (2)(100) = 100 J."
        },
        answers: [
          { id: "a", letter: "A", text: "20 J", is_correct: false },
          { id: "b", letter: "B", text: "50 J", is_correct: false },
          { id: "c", letter: "C", text: "100 J", is_correct: true },
          { id: "d", letter: "D", text: "200 J", is_correct: false }
        ]
      },
      {
        id: 104,
        subject_tag: { uz: "Logika", ru: "Логика", en: "Logic" },
        text: {
          uz: "Ketma-ketlikning keyingi hadini toping: 2, 6, 12, 20, 30, ...",
          ru: "Найдите следующий член числовой последовательности: 2, 6, 12, 20, 30, ...",
          en: "Find the next number in the sequence: 2, 6, 12, 20, 30, ..."
        },
        has_diagram: false,
        explanation: {
          uz: "Ayirmalar: +4, +6, +8, +10. Keyingi ayirma +12 bo'ladi: 30 + 12 = 42 (yoki n·(n+1): 6·7 = 42).",
          ru: "Разности растут на 2: +4, +6, +8, +10, значит следующая +12 ⇒ 30 + 12 = 42.",
          en: "Differences increase by 2 (+4, +6, +8, +10, +12), so 30 + 12 = 42."
        },
        answers: [
          { id: "a", letter: "A", text: "38", is_correct: false },
          { id: "b", letter: "B", text: "40", is_correct: false },
          { id: "c", letter: "C", text: "42", is_correct: true },
          { id: "d", letter: "D", text: "44", is_correct: false }
        ]
      }
    ]
  }
};

// 4. Unified LocalStorage Keys (All Pages + Prep Lead Form)
const STORAGE_KEYS = {
  LANG: 'qabul_lang',
  MAT_LANG: 'qabul_mat_lang',
  STEPS: 'qabul_completed_steps_v1',
  TEST_ANSWERS: 'qabul_sample_answers_v1',
  TEST_CURR_IDX: 'qabul_sample_idx_v1',
  LEAD_SAVED: 'qabul_last_lead'
};

function getLang() {
  const saved = (window.QB && QB.getCookie('qb_lang')) || '';
  return (saved && I18N[saved]) ? saved : 'uz';
}

function setLang(lang) {
  if (!I18N[lang]) return;
  if (window.QB) QB.setCookie('qb_lang', lang);
  applyTranslations();
  
  if (typeof window.onLanguageChanged === 'function') {
    window.onLanguageChanged(lang);
  }
}

function getBrand() {
  return (document.body && document.body.dataset && document.body.dataset.brand) || '';
}

function t(key) {
  const lang = getLang();
  const raw = (I18N[lang] && I18N[lang][key] !== undefined)
    ? I18N[lang][key]
    : (I18N.uz[key] !== undefined ? I18N.uz[key] : key);
  return String(raw).split('{brand}').join(getBrand());
}

function applyTranslations() {
  const lang = getLang();
  document.documentElement.lang = lang;

  document.querySelectorAll('[data-i18n]').forEach(el => {
    const key = el.getAttribute('data-i18n');
    el.textContent = t(key);
  });

  document.querySelectorAll('[data-i18n-placeholder]').forEach(el => {
    const key = el.getAttribute('data-i18n-placeholder');
    el.setAttribute('placeholder', t(key));
  });

  document.querySelectorAll('.lang-btn').forEach(btn => {
    btn.classList.toggle('active', btn.getAttribute('data-lang') === lang);
  });
}

// 5. Modal & Toast Helpers (Prep Course & Global Use)
function showToast(message) {
  const toast = document.getElementById('toastBox');
  if (!toast) return;
  toast.textContent = message;
  toast.classList.add('show');
  setTimeout(() => toast.classList.remove('show'), 4000);
}

function openEnrollModal() {
  const modal = document.getElementById('enrollModal');
  if (modal) modal.classList.add('open');
}

function closeEnrollModal() {
  const modal = document.getElementById('enrollModal');
  if (modal) modal.classList.remove('open');
}

// 6. Common Animations (Sticky Navbar/Subbar, Progress Bars, Smart Count-up)
function initAnimations() {
  const navbar = document.querySelector('.navbar, .navbar-dark');
  const stickySub = document.querySelector('.sticky-subbar');

  window.addEventListener('scroll', () => {
    if (navbar) navbar.classList.toggle('scrolled', window.scrollY > 14);
    if (stickySub) stickySub.classList.toggle('visible', window.scrollY > 340);
  }, { passive: true });

  // Animate progress bars (Pages 2a, 6)
  setTimeout(() => {
    document.querySelectorAll('.progress-fill[data-width]').forEach(bar => {
      bar.style.width = bar.getAttribute('data-width') + '%';
    });
  }, 120);

  // Count-up numbers preserving original decimal places (e.g. 4.9 -> 1 dec, 2.75 -> 2 dec)
  document.querySelectorAll('[data-count]').forEach(el => {
    const raw = el.getAttribute('data-count');
    const target = parseFloat(raw);
    if (isNaN(target)) return;
    const suffix = el.getAttribute('data-suffix') || '';
    const decimals = raw.includes('.') ? raw.split('.')[1].length : 0;
    const duration = 950;
    const start = performance.now();

    function tick(now) {
      const p = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - p, 3);
      const val = target * eased;
      el.textContent = (decimals > 0 ? val.toFixed(decimals) : Math.round(val)) + suffix;
      if (p < 1) requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  });
}

// 7. Bootstrap on DOMContentLoaded
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.lang-btn').forEach(btn => {
    btn.addEventListener('click', () => setLang(btn.getAttribute('data-lang')));
  });

  const modal = document.getElementById('enrollModal');
  if (modal) {
    modal.addEventListener('click', e => {
      if (e.target === modal) closeEnrollModal();
    });
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape') closeEnrollModal();
    });
  }

  const enrollForm = document.getElementById('enrollForm');
  if (enrollForm) {
    enrollForm.addEventListener('submit', e => {
      e.preventDefault();
      const nameInput = document.getElementById('leadName');
      const phoneInput = document.getElementById('leadPhone');
      const nameVal = escapeHTML(nameInput ? nameInput.value.trim() : '');
      const phoneVal = escapeHTML(phoneInput ? phoneInput.value.trim() : '');
      if (!nameVal || !phoneVal) return;

      localStorage.setItem(STORAGE_KEYS.LEAD_SAVED, JSON.stringify({
        name: nameVal,
        phone: phoneVal,
        ts: new Date().toISOString()
      }));
      enrollForm.reset();
      closeEnrollModal();
      showToast(t('toast_sent'));
    });
  }

  applyTranslations();
  initAnimations();
});
