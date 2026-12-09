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

// 2. Тексты интерфейса (UZ / RU / EN) живут в static/i18n/<lang>.json,
//    движок — static/js/i18n.js (window.I18n). Ниже только тонкие обёртки
//    getLang / setLang / t / applyTranslations для скриптов страниц.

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
      name: "TTPU",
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
      tags: ["Italian track", "Muhandislik"],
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
      tags: ["SOCIE", "Muhandislik"],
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
      tags: ["Telekommunikatsiya", "Muhandislik"],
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
    { id: 1, university_track_id: 1, subject_id: 1, target_level: { uz: "Natural → Trigonometriya", ru: "Натуральные числа → Тригонометрия", en: "Natural numbers → Trigonometry" }, goal_chip: { uz: "Trigonometriya", ru: "Тригонометрия", en: "Trigonometry" }, avg_completion_time: { uz: "~ 3 oy", ru: "~ 3 мес.", en: "~ 3 months" } },
    { id: 2, university_track_id: 1, subject_id: 2, target_level: { uz: "Mexanika → Termodinamika", ru: "Механика → Термодинамика", en: "Mechanics → Thermodynamics" }, goal_chip: { uz: "Termodinamika", ru: "Термодинамика", en: "Thermodynamics" }, avg_completion_time: { uz: "~ 2 oy", ru: "~ 2 мес.", en: "~ 2 months" } },
    { id: 3, university_track_id: 1, subject_id: 3, target_level: { uz: "A1 → B2", ru: "A1 → B2", en: "A1 → B2" }, goal_chip: { uz: "B2 Reading", ru: "B2 Reading", en: "B2 Reading" }, avg_completion_time: { uz: "~ 6 oy", ru: "~ 6 мес.", en: "~ 6 months" } },
    { id: 4, university_track_id: 1, subject_id: 4, target_level: { uz: "Bazaviy → Analitik mantiq", ru: "Базовый уровень → Аналитическая логика", en: "Basic → Analytical logic" }, goal_chip: { uz: "Asosiy ko'nikmalar", ru: "Базовые навыки", en: "Core skills" }, avg_completion_time: { uz: "~ 1 oy", ru: "~ 1 мес.", en: "~ 1 month" } }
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
      ru: "Не отмечайте ответы наугад — за каждый неверный ответ снимается 0.25 штрафных балла!",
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
  MAT_LANG: 'qabul_mat_lang',
  STEPS: 'qabul_completed_steps_v1',
  TEST_ANSWERS: 'qabul_sample_answers_v1',
  TEST_CURR_IDX: 'qabul_sample_idx_v1',
  LEAD_SAVED: 'qabul_last_lead'
};

function getLang() {
  return window.I18n ? I18n.getLang() : 'uz';
}

function setLang(lang) {
  return window.I18n ? I18n.setLang(lang) : Promise.resolve(lang);
}

function t(key, params) {
  return window.I18n ? I18n.t(key, params) : key;
}

function applyTranslations(scope) {
  if (window.I18n) I18n.apply(scope || document);
}

// «1+3 yil» / «1+3 года» / «4 years»: foundation + bachelor
function yearsLabel(foundation, bachelor) {
  return foundation
    ? t('common_years_fb', { f: foundation, b: bachelor, n: bachelor })
    : t('common_years', { n: bachelor });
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
// Переключатель языка обслуживает static/js/i18n.js (один обработчик на всю страницу)
document.addEventListener('DOMContentLoaded', () => {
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

  initAnimations();
});
