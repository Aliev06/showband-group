"""Əlavə xidmət səhifələri (SEO, 26.12.2026): /dj/, /canli-musiqi/, /showman/, /instrumental-band/, /nisan/ — AZ / RU / EN.
pages.py bu faylı oxuyub PAGES, SEO, PKMAP və pages_i18n-ə əlavə edir. Faktlar paketlərdən (index.html PK, paketler.py) götürülüb —
qiymətlər mətndə yazılmır, paket blokunda avtomatik göstərilir."""

PAGES = [
 {'slug': 'dj', 'video': 'n_toy_neapoldj', 'img': 'img/pk_toy.webp',
  'title': 'Toy üçün DJ — Bakı | işıqlı geyimdə DJ və disko şou',
  'desc': 'Bakıda toy, nişan, ad günü və korporativ üçün DJ: işıqlı (LED) geyimdə DJ, canlı perkussiya, flashmob və şou effektləri. Dünya hitləri, 70-80-90-cı illər, halay.',
  'h1': 'Toy və tədbirlər üçün <em>DJ</em> — Bakı',
  'lead': 'İşıqlı geyimdə DJ, yanında canlı perkussiya solisti, flashmob və şou effektləri — toyun və ya tədbirin ən enerjili saatını biz aparırıq.',
  'about': [('İşıqlı geyimdə DJ', 'DJ bütün disko proqramını LED geyimdə aparır, zal qaranlıqlaşanda o, səhnənin mərkəzi olur.'),
            ('Canlı perkussiya', 'DJ-in yanında perkussiya solisti darbuka, davul və afro alətlərində canlı ifa edir — elektron musiqi canlı səslənir.'),
            ('Qarışıq repertuar', 'Dünya hitləri, müasir mahnılar, 70-ci, 80-ci, 90-cı illərin sevilən mahnıları, disko və halay bölməsi — hər yaşdan qonaq üçün.')],
  'venues': 'Neapol Saray, Altun Saray və Bakının digər şadlıq saraylarında DJ kimi çıxış etmişik.',
  'wa': 'Salam! Tədbir üçün DJ sifariş etmək istəyirəm.'},
 {'slug': 'canli-musiqi', 'video': 'n_toy_premium', 'img': 'img/pk_toy.webp',
  'title': 'Toy və tədbirlər üçün canlı musiqi — Bakı',
  'desc': 'Bakıda toy, nişan və tədbirlər üçün canlı musiqi: müğənni, tar, saksafon, nağara, saz, instrumental band və DJ — milli və müasir repertuar, səs sistemi daxil.',
  'h1': 'Toy və tədbirlər üçün <em>canlı musiqi</em>',
  'lead': 'Müğənni, tar, canlı alət ifaçıları, işıqlı geyimlərdə instrumental band və DJ — tədbirinizin hər hissəsinə uyğun canlı musiqi bir komandadan.',
  'about': [('Müğənni və canlı alətlər', 'Müğənni canlı alət ifaçıları ilə birlikdə çıxış edir — tədbirdə fonoqram yox, canlı musiqi səslənir.'),
            ('Fon musiqisi', 'Qonaqlar yemək yeyərkən tar ifası və ya yüngül, həzin mahnılar — söhbətə mane olmayan fon.'),
            ('Şou hissəsi', 'Ardınca instrumental band, ritm alətləri və DJ ilə zal ayağa qalxır: popurri, halay, yallı və disko.')],
  'venues': 'Altun Saray, Neapol Saray, Bağçalı Saray və Bakının digər məkanlarında canlı ifa etmişik.',
  'wa': 'Salam! Tədbir üçün canlı musiqi haqqında məlumat almaq istəyirəm.'},
 {'slug': 'showman', 'video': 'mezun', 'img': 'img/pk_mezun.webp',
  'title': 'Showman və aparıcı — toy, ad günü və party | Bakı',
  'desc': 'Bakıda toy, ad günü, məzun gecəsi və party üçün showman-aparıcı: özəl ssenari, konkurslar, oyunlar, flashmob, disko vaxtı işıqlı geyim. DJ və Showband ilə birlikdə.',
  'h1': 'Toy və tədbirlər üçün <em>showman</em> və aparıcı',
  'lead': 'Showman tədbiri əvvəldən sona aparır: rəsmi hissə, konkurslar, oyunlar və flashmob — qonaqlar oturub telefona baxmır, bütün gecə iştirak edir.',
  'about': [('Özəl ssenari', 'Hər tədbir üçün ssenari əvvəlcədən yazılır: girişlər, təqdimatlar, sürpriz anlar və final — hamısı vaxtında.'),
            ('Konkurslar və oyunlar', 'Showman qonaqları oyunlara, müsabiqələrə və flashmoba qatır, mahnıları qonaqlarla birlikdə ifa edir.'),
            ('Disko vaxtı işıqlı geyim', 'Disko başlayanda showman və DJ işıqlı geyimdə səhnəyə çıxır — zal klub atmosferinə keçir.')],
  'venues': 'Bağçalı Saray, Neolit və Bakının digər məkanlarında son zəng, məzun gecəsi, ad günü və toylar aparmışıq.',
  'wa': 'Salam! Tədbir üçün showman-aparıcı haqqında məlumat almaq istəyirəm.'},
 {'slug': 'instrumental-band', 'video': 'band_live', 'img': 'img/pk_toy.webp',
  'title': 'İnstrumental band — işıqlı geyimlərdə canlı şou | Bakı',
  'desc': 'Bakıda instrumental band: işıqlı geyim və eynəklərdə 3 solistin canlı instrumental şousu, feyerverk və pul yağışı effekti. Toy, nişan, korporativ və ad günü üçün; istəsəniz DJ ilə.',
  'h1': '<em>İnstrumental band</em> — işıqlı geyimlərdə canlı şou',
  'lead': 'İşıqlı geyim və eynəklərdə 3 solist, canlı instrumental ifa, feyerverk və pul yağışı effektləri — istənilən tədbirə ayrıca və ya DJ ilə birlikdə.',
  'about': [('3 solist, canlı ifa', 'Band vokalsız, canlı alətlərlə çıxış edir; tanınmış mahnıların instrumental versiyaları zalı tez qızışdırır.'),
            ('İşıq və effektlər', 'İşıqlı geyimlər, işıqlı eynəklər, feyerverk tapançası və pul yağışı — çıxış həm səslə, həm görüntü ilə yadda qalır.'),
            ('Band + DJ', 'Band çıxışından sonra DJ davam edir — enerji düşmür, disko birbaşa başlayır.')],
  'venues': 'Toy, nişan, korporativ, ad günü və son zəng tədbirlərində çıxış edirik; Bakıda və xaricdə.',
  'wa': 'Salam! İnstrumental band haqqında məlumat almaq istəyirəm.'},
 {'slug': 'nisan', 'video': 'toy2', 'img': 'img/pk_toy.webp',
  'title': 'Nişan təşkili Bakıda — musiqi, aparıcı, DJ və şou',
  'desc': 'Bakıda nişan təşkili: aparıcı, tar, müğənni və canlı musiqiçilər, ritm alətləri, Showband, DJ, diskoteka, halay və yallı. Bəy və gəlin üçün xüsusi giriş, səs sistemi daxil.',
  'h1': 'Bakıda <em>nişan</em> təşkili — musiqi və şou',
  'lead': 'Nişanınızı əvvəldən sona biz aparırıq: aparıcı, tar, müğənni və canlı musiqiçilər, Showband, DJ və diskoteka — hamısı bir paketdə.',
  'about': [('Aparıcı və ssenari', 'Aparıcı nişana özəl ssenari yazır, rəsmi hissəni elan edir, bəy və gəlin üçün xüsusi giriş hazırlayır.'),
            ('Canlı musiqi', 'Yemək vaxtı tar ifası, sonra müğənni canlı alət ifaçıları ilə — milli və müasir mahnılar.'),
            ('Şou və diskoteka', 'Konkurslar, oyunlar, Showband çıxışı, halay, yallı və diskoteka ilə gecə yüksək enerji ilə bitir.')],
  'venues': 'Bakının şadlıq saraylarında və restoranlarında nişan və toylar keçirmişik.',
  'wa': 'Salam! Nişan üçün məlumat almaq istəyirəm.'},
]

PKMAP = {'dj': (['toydisko', 'mega', 'mezun'], ['Səs, işıq və səhnə', 'Foto və video']),
         'canli-musiqi': (['nisan', 'band', 'mega'], ['Səs, işıq və səhnə', 'Dekorasiya', 'Foto və video']),
         'showman': (['mezun', 'adgunu', 'nisan'], ['Dekorasiya və tematik dizayn', 'Foto və video']),
         'instrumental-band': (['band', 'mega'], ['Səs, işıq və səhnə', 'Foto və video']),
         'nisan': (['nisan', 'kino', 'band'], ['Dekorasiya və məkan dizaynı', 'Foto, video və Love Story'])}

SEO = {
 'dj': {'h2': 'Bakıda toy DJ-i necə işləyir',
  'p': ['Toyda DJ yalnız musiqi qoymur — gecənin tempini idarə edir. Rəsmi hissədən sonra rəqs blokuna keçid, halay, milli və müasir mahnıların növbələşməsi, finalda isə disko şou: bunların hamısı əvvəlcədən planlanır.',
        'Bizim DJ işıqlı (LED) geyimdə çıxış edir, yanında isə canlı perkussiya solisti olur. Qonaqlarla flashmob, mahnıların birgə ifası, pul atan və konfetti tapançaları kimi şou effektləri gecənin ən enerjili saatını yaradır.',
        'DJ ayrıca və ya instrumental band, showman və canlı musiqi ilə birlikdə sifariş edilə bilər. Mega Disco Show paketində canlı band çıxışı birbaşa diskoya keçir. Toy, nişan, ad günü, məzun gecəsi və korporativlərdə çıxış edirik.'],
  'faq': [('DJ-in repertuarını özümüz seçə bilərik?', 'Bəli. Sevdiyiniz və istəmədiyiniz mahnıları əvvəlcədən yazın — proqramı ona görə qururuq. Əsas repertuar: dünya hitləri, müasir mahnılar, 70-80-90-cı illər, disko və halay.'),
          ('Səs sistemi DJ ilə birlikdə gəlir?', 'Bəli, paketlərə səs sistemi daxildir. Məkanın ölçüsünə görə avadanlığı uyğunlaşdırırıq.')]},
 'canli-musiqi': {'h2': 'Tədbir üçün canlı musiqi necə seçilir',
  'p': ['Canlı musiqi tədbirin hər hissəsində fərqli rol oynayır. Qonaqlar gələndə və yemək vaxtı tar və ya yüngül mahnılar fon yaradır, rəsmi hissədən sonra müğənni və canlı alətlər zalı canlandırır, şou hissəsində isə instrumental band və ritm alətləri enerjini zirvəyə qaldırır.',
        'Showband Group-da müğənni, tar, saksafon, nağara, saz, ritm ansamblı və DJ bir komanda kimi işləyir. Ona görə ayrı-ayrı musiqiçi axtarmağa və onları bir-biri ilə razılaşdırmağa ehtiyac qalmır — proqram bir ssenari üzrə gedir.',
        'Repertuar həm milli, həm müasir mahnılardan ibarətdir: popurri, halay, yallı, dünya hitləri və disko. Tədbirin formatına görə — toy, nişan, korporativ və ya ad günü — tərkibi və müddəti birlikdə seçirik.'],
  'faq': [('Canlı musiqi fonoqramsız olur?', 'Bəli. Müğənni canlı alət ifaçıları ilə birlikdə çıxış edir, instrumental band da canlı çalır.'),
          ('Yalnız fon musiqisi sifariş etmək olar?', 'Bəli. Məsələn, qonaqların qarşılanması və şam yeməyi üçün tar və ya instrumental ifa sifariş edə bilərsiniz.')]},
 'showman': {'h2': 'Showman tədbirdə nə edir',
  'p': ['Showman aparıcı ilə əyləndiricini birləşdirir. O, tədbirin rəsmi hissəsini aparır, təqdimatları və təbrikləri elan edir, sonra isə qonaqları konkurslara, oyunlara və rəqsə qatır.',
        'Hər tədbir üçün özəl ssenari yazırıq: kim nə vaxt danışacaq, sürprizlər hansı anda olacaq, disko nə vaxt başlayacaq. Showman DJ və Showband instrumental qrupu ilə bir komanda kimi işləyir, ona görə keçidlər fasiləsiz olur.',
        'Disko vaxtı showman və DJ işıqlı geyimdə çıxış edir. Son zəng, məzun gecəsi, party, ad günü, nişan və toylar üçün proqramı yaşa və formata görə uyğunlaşdırırıq.'],
  'faq': [('Showman DJ ilə birlikdə gəlir?', 'Bəli. Məzun gecəsi və Party paketində showman-aparıcı, DJ və Showband instrumental qrupu bir komanda kimi işləyir; ayrıca da sifariş edə bilərsiniz.'),
          ('Uşaq və məktəbli tədbirləri üçün də showman var?', 'Bəli. Son zəng, məzun gecəsi və uşaq ad günləri üçün yaşa uyğun oyunlar və musiqi ilə ayrıca proqram hazırlayırıq.')]},
 'instrumental-band': {'h2': 'İnstrumental band hansı tədbirə uyğundur',
  'p': ['İnstrumental band vokalsız, canlı alətlərlə şou proqramıdır. 3 solist işıqlı geyim və eynəklərdə çıxış edir, tanınmış mahnıların instrumental versiyalarını ifa edir. Çıxış qısa, amma çox effektlidir: zal bir neçə dəqiqəyə ayağa qalxır.',
        'Band toy, nişan, korporativ, ad günü və son zəng tədbirlərinə ayrıca nömrə kimi əlavə olunur. Feyerverk tapançası (əl qığılcım effekti) və pul yağışı effekti çıxışı videoda da möhtəşəm göstərir.',
        'İstəsəniz band DJ ilə birlikdə gəlir: əvvəl band çıxış edir, ardınca DJ davam edir. Mega Disco Show paketində isə band çıxışı 1 saatlıq Toy Disko ilə birləşir.'],
  'faq': [('Band çıxışı nə qədər davam edir?', 'Əsas çıxış təxminən 25 dəqiqədir; DJ ilə birlikdə ümumi müddət 35–40 dəqiqəyə çatır.'),
          ('Band başqa şəhərə və ya xaricə gələ bilər?', 'Bəli, Bakıdan kənarda və xaricdə də çıxış edirik. Tarix və məkanı yazın — şərtləri dəqiqləşdirək.')]},
 'nisan': {'h2': 'Bakıda nişan necə təşkil olunur',
  'p': ['Nişan toydan daha kiçik, amma eyni dərəcədə vacib gündür. Aparıcı nişana özəl ssenari yazır: bəy və gəlinin xüsusi girişi, rəsmi hissə, təbriklər və təqdimatlar vaxtında, qarışıqlıq olmadan keçir.',
        'Musiqi hissəsində yemək vaxtı tar ifası fon yaradır, sonra müğənni canlı alət ifaçıları ilə çıxış edir. Ritm alətləri ilə popurri, Showband çıxışı, halay və yallı gecəni canlandırır, finalda isə diskoteka başlayır.',
        'Nişan paketinə səs sistemi, aparıcı, tar, müğənni və canlı musiqiçilər, ritm alətləri, Showband, DJ və diskoteka daxildir. Dekorasiya, foto-video və Love Story ayrıca əlavə oluna bilər — hamısı bir komandadan.'],
  'faq': [('Nişan üçün nə qədər əvvəl müraciət etmək lazımdır?', 'Həftəsonu tarixlər tez dolur, ona görə 1–2 ay əvvəl yazmağı məsləhət görürük. Boş tarix olarsa, daha qısa müddətdə də hazırlaşırıq.'),
          ('Nişan və toyu eyni komanda ilə etmək olar?', 'Bəli. Nişan və toy üçün eyni komanda ilə proqram hazırlayırıq — musiqi, aparıcı, səs-işıq və dekor.')]},
}

LINKS = {'az': {'dj': 'DJ', 'canli-musiqi': 'Canlı musiqi', 'showman': 'Showman', 'instrumental-band': 'İnstrumental band', 'nisan': 'Nişan'},
         'ru': {'dj': 'DJ', 'canli-musiqi': 'Живая музыка', 'showman': 'Шоумен', 'instrumental-band': 'Инструментальный бэнд', 'nisan': 'Помолвка'},
         'en': {'dj': 'DJ', 'canli-musiqi': 'Live music', 'showman': 'Showman', 'instrumental-band': 'Instrumental band', 'nisan': 'Engagement'}}

EXTRA = {
 'ru': {'dj': ['Звук, свет и сцена', 'Фото и видео'], 'canli-musiqi': ['Звук, свет и сцена', 'Декор', 'Фото и видео'],
        'showman': ['Декор и тематический дизайн', 'Фото и видео'], 'instrumental-band': ['Звук, свет и сцена', 'Фото и видео'],
        'nisan': ['Декор и дизайн площадки', 'Фото, видео и Love Story']},
 'en': {'dj': ['Sound, light and stage', 'Photo and video'], 'canli-musiqi': ['Sound, light and stage', 'Decor', 'Photo and video'],
        'showman': ['Decor and themed design', 'Photo and video'], 'instrumental-band': ['Sound, light and stage', 'Photo and video'],
        'nisan': ['Decor and venue design', 'Photo, video and Love Story']},
}

I18N = {'ru': {}, 'en': {}}
I18N['ru']['dj'] = dict(
 title='DJ на свадьбу в Баку — DJ в светящемся костюме и диско-шоу',
 desc='DJ в Баку на свадьбу, помолвку, день рождения и корпоратив: DJ в светящемся (LED) костюме, живая перкуссия, флешмоб и шоу-эффекты. Мировые хиты, 70-е, 80-е, 90-е, халай.',
 h1='<em>DJ</em> на свадьбу и мероприятие в Баку',
 lead='DJ в светящемся костюме, рядом живой перкуссионист, флешмоб и шоу-эффекты — самый энергичный час свадьбы или праздника ведём мы.',
 about=[('DJ в светящемся костюме', 'DJ ведёт всю диско-программу в LED-костюме — когда в зале гаснет свет, он в центре сцены.'),
        ('Живая перкуссия', 'Рядом с DJ солист-перкуссионист играет вживую на дарбуке, давуле и африканских барабанах — электронная музыка звучит живо.'),
        ('Смешанный репертуар', 'Мировые хиты, современные песни, любимые песни 70-х, 80-х и 90-х, диско и блок халая — для гостей любого возраста.')],
 venues='Выступали как DJ в Neapol Saray, Altun Saray и других банкетных залах Баку.',
 wa='Здравствуйте! Хочу заказать DJ на мероприятие.')
I18N['en']['dj'] = dict(
 title='Wedding DJ in Baku — LED costume DJ and disco show',
 desc='DJ in Baku for weddings, engagements, birthdays and corporate events: DJ in a glowing LED costume, live percussion, flashmob and show effects. World hits, 70s, 80s, 90s and halay.',
 h1='<em>DJ</em> for weddings and events in Baku',
 lead='A DJ in a glowing costume, a live percussionist beside him, a flashmob and show effects — we run the most energetic hour of your wedding or party.',
 about=[('DJ in a glowing costume', 'The DJ runs the whole disco set in an LED costume — when the lights go down, he is the centre of the stage.'),
        ('Live percussion', 'Next to the DJ a percussion soloist plays live on darbuka, davul and African drums, so the electronic music sounds live.'),
        ('Mixed repertoire', 'World hits, modern songs, favourites from the 70s, 80s and 90s, disco and a halay block — for guests of every age.')],
 venues='We have played as DJs at Neapol Saray, Altun Saray and other wedding halls in Baku.',
 wa='Hello! I would like to book a DJ for an event.')
I18N['ru']['canli-musiqi'] = dict(
 title='Живая музыка на свадьбу и мероприятие в Баку',
 desc='Живая музыка в Баку на свадьбу, помолвку и мероприятия: певец, тар, саксофон, нагара, саз, инструментальный бэнд и DJ — национальный и современный репертуар, звук включён.',
 h1='<em>Живая музыка</em> на свадьбу и мероприятие',
 lead='Певец, тар, живые музыканты, инструментальный бэнд в светящихся костюмах и DJ — живая музыка для каждой части вашего вечера от одной команды.',
 about=[('Певец и живые инструменты', 'Певец выступает вместе с живыми музыкантами — на мероприятии звучит живая музыка, а не фонограмма.'),
        ('Фоновая музыка', 'Пока гости ужинают — тар или лёгкие, спокойные песни, которые не мешают разговору.'),
        ('Шоу-часть', 'Потом инструментальный бэнд, ритм-секция и DJ поднимают зал: попурри, халай, яллы и диско.')],
 venues='Играли вживую в Altun Saray, Neapol Saray, Bağçalı Saray и на других площадках Баку.',
 wa='Здравствуйте! Хочу узнать о живой музыке на мероприятие.')
I18N['en']['canli-musiqi'] = dict(
 title='Live music for weddings and events in Baku',
 desc='Live music in Baku for weddings, engagements and events: singer, tar, saxophone, naghara, saz, instrumental band and DJ — national and modern repertoire, sound system included.',
 h1='<em>Live music</em> for weddings and events',
 lead='Singer, tar, live musicians, an instrumental band in glowing costumes and a DJ — live music for every part of your event from one team.',
 about=[('Singer and live instruments', 'The singer performs with live musicians — your guests hear live music, not a backing track.'),
        ('Background music', 'While guests have dinner — tar or light, calm songs that leave room for conversation.'),
        ('Show part', 'Then the instrumental band, rhythm section and DJ get the hall on its feet: medleys, halay, yalli and disco.')],
 venues='We have played live at Altun Saray, Neapol Saray, Bağçalı Saray and other venues in Baku.',
 wa='Hello! I would like to know more about live music for an event.')
I18N['ru']['showman'] = dict(
 title='Шоумен и ведущий на свадьбу, день рождения и вечеринку | Баку',
 desc='Шоумен-ведущий в Баку на свадьбу, день рождения, выпускной и вечеринку: свой сценарий, конкурсы, игры, флешмоб, светящийся костюм на дискотеке. Вместе с DJ и Showband.',
 h1='<em>Шоумен</em> и ведущий на свадьбу и праздник',
 lead='Шоумен ведёт мероприятие от начала до конца: официальная часть, конкурсы, игры и флешмоб — гости не сидят в телефонах и участвуют весь вечер.',
 about=[('Свой сценарий', 'Для каждого мероприятия сценарий пишется заранее: выходы, представления, сюрпризы и финал — всё вовремя.'),
        ('Конкурсы и игры', 'Шоумен вовлекает гостей в игры, конкурсы и флешмоб, поёт песни вместе с ними.'),
        ('Светящийся костюм на дискотеке', 'Когда начинается дискотека, шоумен и DJ выходят в светящихся костюмах — зал превращается в клуб.')],
 venues='Вели последние звонки, выпускные, дни рождения и свадьбы в Bağçalı Saray, Neolit и на других площадках Баку.',
 wa='Здравствуйте! Хочу узнать о шоумене-ведущем.')
I18N['en']['showman'] = dict(
 title='Showman and host for weddings, birthdays and parties | Baku',
 desc='Showman and host in Baku for weddings, birthdays, graduations and parties: custom script, contests, games, flashmob, a glowing costume for the disco. Together with the DJ and Showband.',
 h1='<em>Showman</em> and host for weddings and events',
 lead='The showman runs the event from start to finish: the formal part, contests, games and a flashmob — guests stay off their phones and join in all night.',
 about=[('Custom script', 'The script for every event is written in advance: entrances, introductions, surprises and the finale — all on time.'),
        ('Contests and games', 'The showman pulls guests into games, contests and a flashmob and sings songs together with them.'),
        ('Glowing costume for the disco', 'When the disco starts, the showman and the DJ come out in glowing costumes and the hall turns into a club.')],
 venues='We have hosted last bell parties, graduations, birthdays and weddings at Bağçalı Saray, Neolit and other venues in Baku.',
 wa='Hello! I would like to know more about a showman and host.')
I18N['ru']['instrumental-band'] = dict(
 title='Инструментальный бэнд в Баку — живое шоу в светящихся костюмах',
 desc='Инструментальный бэнд в Баку: живое шоу 3 солистов в светящихся костюмах и очках, фейерверк и денежный дождь. Для свадьбы, помолвки, корпоратива и дня рождения; можно с DJ.',
 h1='<em>Инструментальный бэнд</em> — живое шоу в светящихся костюмах',
 lead='3 солиста в светящихся костюмах и очках, живое инструментальное исполнение, фейерверк и денежный дождь — отдельным номером или вместе с DJ.',
 about=[('3 солиста, живое исполнение', 'Бэнд играет без вокала, на живых инструментах; инструментальные версии известных песен быстро заводят зал.'),
        ('Свет и эффекты', 'Светящиеся костюмы и очки, фейерверк-пистолет и денежный дождь — выступление запоминается и звуком, и картинкой.'),
        ('Бэнд + DJ', 'После бэнда сразу продолжает DJ — энергия не падает, дискотека начинается без паузы.')],
 venues='Выступаем на свадьбах, помолвках, корпоративах, днях рождения и последних звонках — в Баку и за рубежом.',
 wa='Здравствуйте! Хочу узнать об инструментальном бэнде.')
I18N['en']['instrumental-band'] = dict(
 title='Instrumental band in Baku — live show in glowing costumes',
 desc='Instrumental band in Baku: a live show by 3 soloists in glowing costumes and glasses, with fireworks and a money rain effect. For weddings, engagements, corporate events and birthdays; DJ optional.',
 h1='<em>Instrumental band</em> — live show in glowing costumes',
 lead='3 soloists in glowing costumes and glasses, live instrumental playing, fireworks and a money rain — as a separate act or together with the DJ.',
 about=[('3 soloists, live playing', 'The band plays live instruments without vocals; instrumental versions of well-known songs warm up the hall fast.'),
        ('Light and effects', 'Glowing costumes and glasses, a firework gun and a money rain — the show is remembered for the sound and the picture.'),
        ('Band + DJ', 'Right after the band the DJ takes over, so the energy does not drop and the disco starts without a pause.')],
 venues='We play at weddings, engagements, corporate events, birthdays and last bell parties — in Baku and abroad.',
 wa='Hello! I would like to know more about the instrumental band.')
I18N['ru']['nisan'] = dict(
 title='Организация помолвки в Баку — музыка, ведущий, DJ и шоу',
 desc='Организация помолвки в Баку: ведущий, тар, певец с живыми музыкантами, ритм-инструменты, Showband, DJ, дискотека, халай и яллы. Особый выход жениха и невесты, звук включён.',
 h1='Организация <em>помолвки</em> в Баку — музыка и шоу',
 lead='Ведём вашу помолвку от начала до конца: ведущий, тар, певец с живыми музыкантами, Showband, DJ и дискотека — всё в одном пакете.',
 about=[('Ведущий и сценарий', 'Ведущий пишет сценарий под вашу помолвку, объявляет официальную часть и готовит особый выход жениха и невесты.'),
        ('Живая музыка', 'Во время ужина — тар, затем певец с живыми музыкантами: национальные и современные песни.'),
        ('Шоу и дискотека', 'Конкурсы, игры, выступление Showband, халай, яллы и дискотека — вечер заканчивается на высокой энергии.')],
 venues='Проводили помолвки и свадьбы в банкетных залах и ресторанах Баку.',
 wa='Здравствуйте! Хочу узнать о помолвке.')
I18N['en']['nisan'] = dict(
 title='Engagement party in Baku — music, host, DJ and show',
 desc='Engagement party in Baku: host, tar, singer with live musicians, rhythm instruments, Showband, DJ, disco, halay and yalli. A special entrance for the couple, sound system included.',
 h1='<em>Engagement party</em> in Baku — music and show',
 lead='We run your engagement from start to finish: host, tar, singer with live musicians, Showband, DJ and disco — all in one package.',
 about=[('Host and script', 'The host writes a script for your engagement, announces the formal part and prepares a special entrance for the couple.'),
        ('Live music', 'Tar during dinner, then the singer with live musicians: national and modern songs.'),
        ('Show and disco', 'Contests, games, the Showband act, halay, yalli and the disco — the night ends on high energy.')],
 venues='We have held engagements and weddings at wedding halls and restaurants in Baku.',
 wa='Hello! I would like to know more about an engagement party.')

SEO_I18N = {'ru': {}, 'en': {}}
SEO_I18N['ru']['dj'] = {'h2': 'Как работает DJ на свадьбе в Баку', 'p': [
 'На свадьбе DJ не просто ставит музыку — он управляет темпом вечера. Переход от официальной части к танцам, халай, чередование национальных и современных песен, а в финале диско-шоу: всё это планируется заранее.',
 'Наш DJ выступает в светящемся (LED) костюме, а рядом с ним — живой перкуссионист. Флешмоб с гостями, совместное исполнение песен, шоу-эффекты вроде пистолетов с деньгами и конфетти делают этот час самым энергичным за вечер.',
 'DJ можно заказать отдельно или вместе с инструментальным бэндом, шоуменом и живой музыкой. В пакете Mega Disco Show выступление живого бэнда сразу переходит в дискотеку. Работаем на свадьбах, помолвках, днях рождения, выпускных и корпоративах.'],
 'faq': [('Можно ли выбрать репертуар самим?', 'Да. Напишите заранее, какие песни вы любите и какие ставить не нужно, — построим программу под вас. Основа: мировые хиты, современные песни, 70-е, 80-е, 90-е, диско и халай.'),
         ('Звук идёт вместе с DJ?', 'Да, звуковая система входит в пакеты. Оборудование подбираем под размер площадки.')]}
SEO_I18N['en']['dj'] = {'h2': 'How a wedding DJ works in Baku', 'p': [
 'At a wedding the DJ does more than play music — he runs the pace of the night. The move from the formal part to the dance block, halay, national songs alternating with modern ones and a disco show at the end are all planned in advance.',
 'Our DJ performs in a glowing LED costume with a live percussionist beside him. A flashmob with the guests, songs sung together and show effects such as money and confetti guns make this the most energetic hour of the night.',
 'You can book the DJ alone or with the instrumental band, the showman and live music. In the Mega Disco Show package the live band goes straight into the disco. We play at weddings, engagements, birthdays, graduations and corporate events.'],
 'faq': [('Can we choose the repertoire ourselves?', 'Yes. Send us the songs you love and the ones to skip in advance and we will build the set around them. The core: world hits, modern songs, the 70s, 80s and 90s, disco and halay.'),
         ('Does the sound system come with the DJ?', 'Yes, the packages include a sound system. We scale the equipment to the size of the venue.')]}
SEO_I18N['ru']['canli-musiqi'] = {'h2': 'Как выбрать живую музыку на мероприятие', 'p': [
 'В каждой части вечера живая музыка играет свою роль. Когда гости собираются и ужинают, тар или лёгкие песни создают фон; после официальной части певец и живые инструменты оживляют зал; в шоу-части инструментальный бэнд и ритм-секция поднимают энергию до максимума.',
 'В Showband Group певец, тар, саксофон, нагара, саз, ритм-ансамбль и DJ работают одной командой. Не нужно искать отдельных музыкантов и договариваться между ними — программа идёт по одному сценарию.',
 'Репертуар — национальные и современные песни: попурри, халай, яллы, мировые хиты и диско. Состав и длительность подбираем вместе под формат: свадьба, помолвка, корпоратив или день рождения.'],
 'faq': [('Музыка звучит без фонограммы?', 'Да. Певец выступает с живыми музыкантами, инструментальный бэнд тоже играет вживую.'),
         ('Можно заказать только фоновую музыку?', 'Да. Например, тар или инструментальное исполнение для встречи гостей и ужина.')]}
SEO_I18N['en']['canli-musiqi'] = {'h2': 'How to choose live music for your event', 'p': [
 'Live music plays a different role in each part of an event. While guests arrive and have dinner, tar or light songs set the background; after the formal part the singer and live instruments bring the hall to life; in the show part the instrumental band and rhythm section push the energy to the top.',
 'At Showband Group the singer, tar, saxophone, naghara, saz, rhythm ensemble and DJ work as one team. You do not need to find separate musicians and get them to agree — the programme follows one script.',
 'The repertoire mixes national and modern songs: medleys, halay, yalli, world hits and disco. We choose the line-up and length together to fit the format — wedding, engagement, corporate event or birthday.'],
 'faq': [('Is the music live, without a backing track?', 'Yes. The singer performs with live musicians and the instrumental band plays live too.'),
         ('Can we book background music only?', 'Yes. For example, tar or an instrumental set for the welcome and dinner.')]}
SEO_I18N['ru']['showman'] = {'h2': 'Что делает шоумен на мероприятии', 'p': [
 'Шоумен соединяет ведущего и аниматора. Он ведёт официальную часть, объявляет поздравления и выступления, а потом вовлекает гостей в конкурсы, игры и танцы.',
 'Для каждого мероприятия пишем свой сценарий: кто и когда говорит, в какой момент сюрпризы, когда начинается дискотека. Шоумен работает одной командой с DJ и инструментальной группой Showband, поэтому переходы идут без пауз.',
 'На дискотеке шоумен и DJ выступают в светящихся костюмах. Программу подстраиваем под возраст и формат: последний звонок, выпускной, вечеринка, день рождения, помолвка или свадьба.'],
 'faq': [('Шоумен работает вместе с DJ?', 'Да. В пакете «Выпускной и Party» шоумен-ведущий, DJ и инструментальная группа Showband работают одной командой; можно заказать и отдельно.'),
         ('Есть программа для детей и школьников?', 'Да. Для последнего звонка, выпускного и детских дней рождения готовим отдельную программу с играми и музыкой по возрасту.')]}
SEO_I18N['en']['showman'] = {'h2': 'What a showman does at an event', 'p': [
 'A showman combines a host and an entertainer. He runs the formal part, announces toasts and performances, and then pulls the guests into contests, games and dancing.',
 'We write a script for every event: who speaks when, when the surprises happen, when the disco starts. The showman works as one team with the DJ and the Showband instrumental group, so the transitions have no gaps.',
 'For the disco the showman and the DJ perform in glowing costumes. We adapt the programme to the age and format: last bell, graduation, party, birthday, engagement or wedding.'],
 'faq': [('Does the showman come with a DJ?', 'Yes. In the Graduation & Party package the showman-host, DJ and the Showband instrumental group work as one team; you can also book them separately.'),
         ('Is there a programme for children and school events?', 'Yes. For last bell, graduation and kids’ birthdays we prepare a separate programme with age-appropriate games and music.')]}
SEO_I18N['ru']['instrumental-band'] = {'h2': 'Для какого мероприятия подходит инструментальный бэнд', 'p': [
 'Инструментальный бэнд — шоу-программа на живых инструментах без вокала. 3 солиста выступают в светящихся костюмах и очках и играют инструментальные версии известных песен. Выступление короткое, но очень эффектное: зал встаёт за несколько минут.',
 'Бэнд добавляется отдельным номером к свадьбе, помолвке, корпоративу, дню рождения или последнему звонку. Фейерверк-пистолет (ручные искры) и денежный дождь эффектно смотрятся и на видео.',
 'По желанию бэнд приезжает вместе с DJ: сначала играет бэнд, затем продолжает DJ. А в пакете Mega Disco Show выступление бэнда объединено с часом Toy Disko.'],
 'faq': [('Сколько длится выступление бэнда?', 'Основное выступление — около 25 минут; вместе с DJ — 35–40 минут.'),
         ('Бэнд может выступить в другом городе или за рубежом?', 'Да, выступаем и за пределами Баку, и за рубежом. Напишите дату и место — обсудим условия.')]}
SEO_I18N['en']['instrumental-band'] = {'h2': 'Which events suit an instrumental band', 'p': [
 'The instrumental band is a show on live instruments without vocals. 3 soloists perform in glowing costumes and glasses and play instrumental versions of well-known songs. The set is short but very striking: the hall is on its feet within minutes.',
 'The band can be added as a separate act to a wedding, engagement, corporate event, birthday or last bell party. The firework gun (hand sparks) and the money rain look great on video too.',
 'If you like, the band comes with the DJ: first the band plays, then the DJ takes over. In the Mega Disco Show package the band set is combined with an hour of Toy Disko.'],
 'faq': [('How long does the band play?', 'The main set is about 25 minutes; with the DJ the total is 35–40 minutes.'),
         ('Can the band play in another city or abroad?', 'Yes, we perform outside Baku and abroad. Send us the date and venue and we will agree the terms.')]}
SEO_I18N['ru']['nisan'] = {'h2': 'Как проходит организация помолвки в Баку', 'p': [
 'Помолвка меньше свадьбы, но не менее важна. Ведущий пишет сценарий под вашу помолвку: особый выход жениха и невесты, официальная часть, поздравления и представления проходят вовремя и без суеты.',
 'В музыкальной части во время ужина звучит тар, затем выступает певец с живыми музыкантами. Попурри на ритм-инструментах, выступление Showband, халай и яллы оживляют вечер, а в финале начинается дискотека.',
 'В пакет помолвки входят звук, ведущий, тар, певец с живыми музыкантами, ритм-инструменты, Showband, DJ и дискотека. Декор, фото и видео и Love Story можно добавить отдельно — всё от одной команды.'],
 'faq': [('За сколько обращаться для помолвки?', 'Выходные даты быстро заняты, поэтому советуем писать за 1–2 месяца. Если дата свободна, подготовимся и быстрее.'),
         ('Можно сделать помолвку и свадьбу одной командой?', 'Да. Для помолвки и свадьбы готовим программу одной командой — музыка, ведущий, звук, свет и декор.')]}
SEO_I18N['en']['nisan'] = {'h2': 'How an engagement party is organised in Baku', 'p': [
 'An engagement is smaller than a wedding but just as important. The host writes a script for your engagement: a special entrance for the couple, the formal part, toasts and introductions run on time and without fuss.',
 'In the music part tar plays during dinner, then the singer performs with live musicians. A medley on rhythm instruments, the Showband act, halay and yalli bring the night to life, and at the end the disco starts.',
 'The engagement package includes sound, host, tar, singer with live musicians, rhythm instruments, Showband, DJ and disco. Decor, photo and video and a Love Story can be added separately — all from one team.'],
 'faq': [('How far in advance should we book an engagement?', 'Weekend dates fill up fast, so we recommend writing 1–2 months ahead. If the date is free, we can prepare sooner.'),
         ('Can the same team do the engagement and the wedding?', 'Yes. We prepare both with one team — music, host, sound, light and decor.')]}
