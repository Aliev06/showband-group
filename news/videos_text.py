"""Video səhifələri üçün izah mətni (SEO): /videolar/ və hər kateqoriya, AZ/RU/EN.
Faktlar saytdakı xidmət səhifələrindən götürülüb (pages.py). Yeni fakt əlavə edəndə hər üç dildə yazın.
Açar — kateqoriya slug-ı ('' = bütün videolar). Dəyər: (h2, [abzaslar], xidmət səhifəsi slug-ı və ya '')."""

VT = {
 'az': {
  '': ('Showband Group səhnədə necə görünür',
       ['Bu səhifədəki videolar Showband Group-un real tədbirlərindən çəkilib: toylar, nişanlar, korporativ gecələr, ad günləri, son zəng və party gecələri, toy açılışları və instrumental band çıxışları. Montaj və ya studiya yazısı deyil — zalda qonaqların gördüyü kimi.',
        'Hər tədbirdə musiqi, aparıcı, səs, işıq və şou bir komandadan gəlir: canlı band, DJ, showman, lazer və işıq şousu. Videolara baxıb sizə uyğun formatı seçin, sonra tarix, məkan və qonaq sayını yazın — proqramı və qiyməti dəqiqləşdirək. Bakıda və xaricdə çıxış edirik.'], ''),
  'toy': ('Toy və nişan videoları',
          ['Toy videolarında gecənin əsas anlarını görəcəksiniz: gəlin-bəyin girişi, ilk rəqs, canlı band və showman-ın zalı ayağa qaldırdığı hissələr, final şou. Altun Saray, Neapol Saray və Bakının digər şadlıq saraylarında çıxış etmişik.',
           'Toyda canlı band, saksafon, nağara, saz və DJ birləşir — həm milli, həm müasir repertuar. Ssenari əvvəlcədən yazılır: hansı mahnı nə vaxt səslənəcək, sürprizlər nə vaxt olacaq. Nişan üçün də eyni komanda ilə proqram hazırlayırıq.'], 'toy'),
  'instrumental-band': ('İnstrumental band videoları',
          ['İnstrumental band — vokalsız, canlı alətlərlə ifa: saksafon, nağara, saz və ritm alətləri. Qonaqların qarşılanması, şam yeməyi və ya tədbirin rəsmi hissəsi üçün fon musiqisi, sonra isə enerjili şou nömrələri.',
           'Band toy, nişan, korporativ və ad günü proqramına əlavə oluna bilər, ayrıca çıxış kimi də sifariş edilir. Videolara baxın və tədbirinizin hansı hissəsində canlı ifa istədiyinizi yazın.'], 'instrumental-band'),
  'korporativ': ('Korporativ tədbir videoları',
          ['Korporativ videolarda şirkət gecələri, təqdimatlar və bayram proqramlarından anlar var: aparıcı, interaktiv oyunlar, canlı musiqi və diskoteka. Rəsmi hissədən əyləncəyə keçid ssenaridə əvvəlcədən planlanır.',
           'Səhnə, işıq və dekor şirkətin brend rənglərinə uyğun hazırlanır. Yeni il korporativləri üçün dekabr tarixləri tez dolur, ona görə 1–2 ay əvvəl yazmağı məsləhət görürük.'], 'korporativ'),
  'ad-gunu': ('Ad günü videoları',
          ['Ad günü videolarında DJ, showman-ın oyunları və müsabiqələri, lazer və işıq şousu, tort anı görünür. Həm uşaq, həm böyük ad günləri təşkil edirik; Neolit və Bakının digər məkanlarında ad günləri keçirmişik.',
           'Proqram ad günü sahibinin zövqünə, qonaq sayına və məkana görə qurulur, dekor isə seçdiyiniz mövzu və rənglərdə hazırlanır. Kiçik məkan üçün səs və işıq avadanlığını uyğunlaşdırırıq.'], 'ad-gunu'),
  'party': ('Son zəng və party videoları',
          ['Son zəng, məzun gecəsi və party videolarında DJ setləri, showman, lazer və işıq şousu var — adi zal bir neçə dəqiqəyə klub atmosferinə çevrilir.',
           'Gənclər üçün proqramda müasir musiqi, oyunlar və rəqs üstünlük təşkil edir. Tarix, məkan və iştirakçı sayını yazın — uyğun proqramı təklif edək.'], 'ad-gunu'),
  'acilis': ('Açılış videoları',
          ['Restoran, mağaza və yeni məkanların açılışları, eləcə də toyun açılış anları: canlı musiqi, işıqlı geyimlərdə Showband, DJ və şou effektləri ilə qonaqların ilk dəqiqədən diqqətini çəkirik.',
           'Açılışın proqramı məkana və auditoriyaya görə qurulur: qonaqların qarşılanması, lent kəsmə anı, şou nömrələri və musiqi. Tarix və məkanı yazın — proqramı birlikdə hazırlayaq.'], ''),
  'diger': ('Digər çıxışlar',
          ['Bu bölmədə xüsusi tədbirlərdən, açılışlardan və digər çıxışlardan videolar toplanıb. Hər tədbir üçün proqramı ayrıca hazırlayırıq: musiqi, aparıcı, səs, işıq və şou.',
           'Tədbiriniz yuxarıdakı kateqoriyalara uyğun gəlmirsə, sadəcə formatı yazın — imkanlarımızı və qiyməti deyək.'], ''),
 },
 'ru': {
  '': ('Как Showband Group выглядит на сцене',
       ['Видео на этой странице сняты на настоящих мероприятиях Showband Group: свадьбах, помолвках, корпоративах, днях рождения, последних звонках и вечеринках, открытиях свадеб и выступлениях инструментального бэнда. Это не студийная запись — так, как это видели гости в зале.',
        'На каждом мероприятии музыка, ведущий, звук, свет и шоу — от одной команды: живой бэнд, DJ, шоумен, лазерное и световое шоу. Посмотрите видео, выберите подходящий формат и напишите дату, площадку и число гостей — уточним программу и цену. Выступаем в Баку и за рубежом.'], ''),
  'toy': ('Видео со свадеб и помолвок',
          ['В свадебных видео — главные моменты вечера: выход жениха и невесты, первый танец, живой бэнд и шоумен, которые поднимают весь зал, финальное шоу. Мы выступали в Altun Saray, Neapol Saray и других банкетных залах Баку.',
           'На свадьбе живой бэнд, саксофон, нагара, саз и DJ работают вместе — национальный и современный репертуар. Сценарий пишется заранее: какая песня и когда звучит, когда сюрпризы. Помолвку готовим той же командой.'], 'toy'),
  'instrumental-band': ('Видео инструментального бэнда',
          ['Инструментальный бэнд — живые инструменты без вокала: саксофон, нагара, саз и ритм-секция. Фоновая музыка для встречи гостей, ужина или официальной части, а затем энергичные шоу-номера.',
           'Бэнд можно добавить к программе свадьбы, помолвки, корпоратива или дня рождения, а можно заказать отдельным выступлением. Посмотрите видео и напишите, в какой части вечера нужна живая музыка.'], 'instrumental-band'),
  'korporativ': ('Видео с корпоративов',
          ['В корпоративных видео — моменты с вечеров компаний, презентаций и праздничных программ: ведущий, интерактивные игры, живая музыка и дискотека. Переход от официальной части к развлекательной заранее заложен в сценарий.',
           'Сцена, свет и декор готовятся в фирменных цветах компании. Декабрьские даты под новогодние корпоративы разбирают быстро, поэтому советуем писать за 1–2 месяца.'], 'korporativ'),
  'ad-gunu': ('Видео с дней рождения',
          ['В видео с дней рождения — DJ, игры и конкурсы шоумена, лазерное и световое шоу, вынос торта. Организуем и детские, и взрослые дни рождения; проводили их в Neolit и других площадках Баку.',
           'Программа строится под вкус именинника, число гостей и площадку, а декор — в выбранной теме и цветах. Для небольшого зала подбираем звук и свет по размеру.'], 'ad-gunu'),
  'party': ('Видео с последних звонков и вечеринок',
          ['В видео с последних звонков, выпускных и вечеринок — DJ-сеты, шоумен, лазерное и световое шоу: обычный зал за несколько минут превращается в клуб.',
           'В программе для молодёжи — современная музыка, игры и танцы. Напишите дату, площадку и число участников — предложим подходящую программу.'], 'ad-gunu'),
  'acilis': ('Видео с открытий',
          ['Открытия ресторанов, магазинов и новых площадок, а также открытие свадебного вечера: живая музыка, Showband в светящихся костюмах, DJ и шоу-эффекты привлекают внимание гостей с первой минуты.',
           'Программа открытия строится под площадку и аудиторию: встреча гостей, момент перерезания ленты, шоу-номера и музыка. Напишите дату и место — подготовим программу вместе.'], ''),
  'diger': ('Другие выступления',
          ['Здесь собраны видео со специальных мероприятий, открытий и других выступлений. Для каждого события программу готовим отдельно: музыка, ведущий, звук, свет и шоу.',
           'Если ваше мероприятие не подходит ни под одну категорию, просто опишите формат — расскажем, что можем сделать и сколько это стоит.'], ''),
 },
 'en': {
  '': ('What Showband Group looks like on stage',
       ['The videos on this page were filmed at real Showband Group events: weddings, engagements, corporate nights, birthdays, last bell and party nights, wedding openings and instrumental band shows. No studio recordings — just what the guests in the hall saw.',
        'At every event the music, host, sound, lighting and show come from one team: live band, DJ, showman, laser and light show. Watch the videos, pick the format that suits you, then send us the date, venue and number of guests and we will confirm the programme and price. We perform in Baku and abroad.'], ''),
  'toy': ('Wedding and engagement videos',
          ['The wedding videos show the key moments of the night: the couple\'s entrance, the first dance, the live band and showman getting the whole hall on its feet, and the final show. We have performed at Altun Saray, Neapol Saray and other wedding halls in Baku.',
           'At a wedding the live band, saxophone, naghara, saz and DJ play together — national and modern repertoire. The script is written in advance: which song plays when and when the surprises happen. We prepare engagements with the same team.'], 'toy'),
  'instrumental-band': ('Instrumental band videos',
          ['The instrumental band plays live instruments without vocals: saxophone, naghara, saz and rhythm section. Background music for welcoming guests, dinner or the formal part, followed by high-energy show numbers.',
           'The band can be added to a wedding, engagement, corporate or birthday programme, or booked as a separate performance. Watch the videos and tell us which part of your event needs live music.'], 'instrumental-band'),
  'korporativ': ('Corporate event videos',
          ['The corporate videos show moments from company nights, presentations and holiday programmes: the host, interactive games, live music and the disco. The move from the formal part to the entertainment is planned in the script in advance.',
           'The stage, lighting and decor are prepared in your company\'s brand colours. December dates for New Year corporate parties go fast, so we recommend writing 1–2 months ahead.'], 'korporativ'),
  'ad-gunu': ('Birthday videos',
          ['The birthday videos show the DJ, the showman\'s games and contests, the laser and light show and the cake moment. We organise both children\'s and adult birthdays and have held them at Neolit and other venues in Baku.',
           'The programme is built around the birthday person\'s taste, the number of guests and the venue, and the decor follows the theme and colours you choose. For a small venue we scale the sound and lighting to fit.'], 'ad-gunu'),
  'party': ('Last bell and party videos',
          ['The last bell, graduation and party videos show DJ sets, the showman and the laser and light show — an ordinary hall turns into a club in a few minutes.',
           'Programmes for young people focus on modern music, games and dancing. Send us the date, venue and number of guests and we will suggest a programme.'], 'ad-gunu'),
  'acilis': ('Opening videos',
          ['Openings of restaurants, shops and new venues, as well as the opening of a wedding night: live music, Showband in glowing costumes, a DJ and show effects catch the guests\' attention from the first minute.',
           'The opening programme is built around the venue and the audience: welcoming guests, the ribbon-cutting moment, show numbers and music. Send us the date and venue and we will prepare the programme together.'], ''),
  'diger': ('Other performances',
          ['This section collects videos from special events, openings and other performances. We prepare the programme separately for each event: music, host, sound, lighting and show.',
           'If your event does not fit any of the categories, just describe the format and we will tell you what we can do and what it costs.'], ''),
 },
}

SVC = {'az': 'Ətraflı: {} səhifəsi', 'ru': 'Подробнее: страница «{}»', 'en': 'More: {} page'}
SVN = {'toy': ['Toy və nişan', 'Свадьба и помолвка', 'Weddings & engagements'],
       'korporativ': ['Korporativ', 'Корпоратив', 'Corporate events'],
       'ad-gunu': ['Ad günü və party', 'День рождения и party', 'Birthdays & parties'],
       'instrumental-band': ['İnstrumental band', 'Инструментальный бэнд', 'Instrumental band']}


def block(slug, lang, rel):
    """Video səhifəsinin altına qoyulan mətn bloku (HTML)."""
    from build_news import E
    h2, ps, svc = VT[lang][slug]
    li = {'az': 0, 'ru': 1, 'en': 2}[lang]
    link = (f'<p><a href="{rel}{svc}/">{E(SVC[lang].format(SVN[svc][li]))} →</a></p>' if svc else '')
    return ('<section class="vtx"><h2>' + E(h2) + '</h2>' + ''.join(f'<p>{E(p)}</p>' for p in ps) + link + '</section>')
