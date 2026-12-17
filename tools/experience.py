import json, html, urllib.parse
from catalog_view import render_catalog
from product_details import load_details,product_card as render_product_card,family_cards
from refinements import phone_dialog,branch_section

FAMILIES=[('all','كل القطع'),('hydraulic','الهيدروليك والقير'),('brakes','الفرامل'),('suspension','الهواء والتعليق'),('filters','الفلاتر'),('body','تجهيزات الشاحنة'),('trailer','المقطورات')]
ALIASES={
'g01':'مضخة مضخات طرمبة طرمبات هيدروليك hydraulic pump',
'g02':'بلف بلوف صمام صمامات هيدروليك hydraulic valve',
'g03':'مجموعة مجموعات قير جير gearbox ناقل حركة',
'g04':'مفتاح مفاتيح غمارة غماره كابينة كابينه cabin control',
'g05':'خزان خزانات هيدروليك تنك تانكي تانك hydraulic tank',
'g06':'وحدة وحدات تحكم هيدروليك عصا كنترول hydraulic control',
'g07':'بستم بساتم سلندر سيلندر هيدروليك cylinder',
'g08':'طقم اطقم اصلاح إصلاح بستم بساتم هيدروليك صوف جلد سيلات seal kit',
'g09':'ملحق ملحقات هيدروليك لي ليات وصلات قفيز hydraulic accessories',
'g10':'عمود أعمدة قير جير shaft',
'g11':'منفاخ منافخ منافيخ هواء بالون بالونات مخدة مخدات air spring',
'g12':'فحمة فحمات فحم فرامل brake pad',
'g13':'قماش قماشة قماشات فرامل brake lining',
'g14':'قبقاب قباقيب حذاء أحذية احذية فرامل brake shoe',
'g15':'باكم بواكم فرامل غرفة غرف brake chamber',
'g16':'دسك دسكات ديسك أقراص فرامل brake disc',
'g17':'هوب هوبات فلنجة فلنجات صرة صرر drum hub',
'g18':'كليبر كليبرات كاليبر فرامل اطقم اصلاح caliper',
'g19':'فلتر فلاتر فلتر هواء air filter',
'g20':'ذراع أذرعة دركسون دركسيون توجيه رباط رباطات steering v rod',
'g21':'مساعد مساعدات غمارة كابينة كابينه cabin shock',
'g22':'مساعد مساعدات شاصي شاسيه شاص shock absorber',
'g23':'قربة قرب ماء موية مويه تانكي كارتير كارتيرات زيت oil pan expansion tank',
'g24':'ماكينة مكينة ماكينه زجاج قزاز window motor',
'g25':'جلدة جلب جلبة جلبه توازن ربلة rubber bushing',
'g26':'شكمان شكمانات عادم اكزوزت exhaust',
'g27':'راحة راحه جر سحب fifth wheel صحن',
'g28':'خزان خزانات تنك تانكي تانك ديزل وقود fuel tank',
'g29':'جنط جنوط كفر كفرات rim wheel',
'g30':'ملحق ملحقات مقطورة مقطورات تريلة تريلات trailer accessories'}
NAMES=['مضخة هيدروليك','بلف هيدروليك','مجموعة قير','مفتاح غمارة','خزان هيدروليك','وحدة تحكم هيدروليكية','بساتم هيدروليك','طقم إصلاح بساتم','ملحقات أنظمة الهيدروليك','عمود قير','منفاخ هواء','فحمات فرامل','قماشات فرامل','قبقاب فرامل','باكم فرامل','دسك فرامل','هوبات وفلنجات','كليبرات وملحقات إصلاح','فلتر هواء','أذرعة دركسيون ورباطات','مساعد غمارة','مساعد شاسيه','قرب ماء وكارتيرات زيت','ماكينة زجاج','جلب توازن','قطع الشكمان','راحة جر وملحقاتها','خزان ديزل','جنوط كفرات','ملحقات المقطورات']
VISUAL_NAMES={
 **{f'p26-x{x}':('قربة ماء','قربة قرب ماء موية مويه خزان ماء water expansion tank') for x in [1362,1363,1364,1365]},
 **{f'p26-x{x}':('كارتير زيت','كارتير كارتيرات زيت حوض زيت oil pan') for x in [1366,1367,1368,1369]},
 'p33-x1792':('أرجل مقطورات','رجل أرجل ارجل ساق سيقان تريلة تريلات مقطورة مقطورات landing leg'),
 'p33-x1796':('وصلات هواء للمقطورات','وصلة وصلات هواء مقطورة تريلة احمر اصفر air coupling'),
 'p33-x1797':('ليات هواء للمقطورات','لي ليات هواء مقطورة مقطورات تريلة تريلات air hose'),
 'p33-x1799':('مصدات عجلات','مصد مصدات عجلة عجلات كفر كفرات صدة صدات مقطورة wheel chock'),
}

def family(g):
 n=g['order']
 if n<=10:return 'hydraulic'
 if 12<=n<=18:return 'brakes'
 if n in [11,20,21,22,25]:return 'suspension'
 if n==19:return 'filters'
 if n in [27,30]:return 'trailer'
 return 'body'

def install(ns):
 C=ns['C'];ROOT=ns['ROOT'];DIST=ns['DIST'];esc=ns['esc'];icon=ns['icon'];button=ns['button'];wa=ns['wa'];pageurl=ns['pageurl'];representative=ns['representative'];BASE=ns['BASE']
 details=load_details(ROOT,C)
 oldwrite=ns['write'];oldfooter=ns['footer'];oldheading=ns['heading'];oldcontactstrip=ns['contactstrip']
 records=[];groups=[]
 for g in C:
  groups.append(dict(id=g['id'],name=g['name'],english=g['english'],aliases=ALIASES[g['id']],family=family(g),count=len(g['images']),href=pageurl(g),image=representative(g)))
  for im in g['images']:
   ref='RT-'+im['id'].upper()
   editorial=details[im['id']]
   contact=wa(editorial['title']+' (مرجع الصورة: '+ref+')')
   title,aliases=VISUAL_NAMES.get(im['id'],(NAMES[g['order']-1],ALIASES[g['id']]))
   records.append(dict(id=im['id'],ref=ref,title=editorial['title'],description=editorial['description'],specific=im['id'] in VISUAL_NAMES,group=g['name'],groupId=g['id'],english=g['english'],aliases=aliases,family=family(g),src=im['src'],width=im['width'],height=im['height'],href=pageurl(g),contact=contact,order=len(records)))
 (DIST/'catalog-data.json').write_text(json.dumps(dict(groups=groups,items=records),ensure_ascii=False,separators=(',',':')))

 def product_card(a):
  return render_product_card(a,esc,icon)

 def dialog():
  return '<dialog id="product-dialog" class="image-dialog" aria-labelledby="dialog-title"><div class="dialog-top"><strong id="dialog-title"></strong><button class="icon-btn" data-close-dialog aria-label="إغلاق الصورة">'+icon('close')+'</button></div><p class="dialog-description" id="dialog-description"></p><div class="dialog-body"><img id="dialog-image" alt=""></div><div class="dialog-foot"><span class="dialog-ref" id="dialog-ref"></span><a class="btn btn-yellow" id="dialog-contact" href="'+esc(wa())+'" target="_blank" rel="noopener noreferrer">'+icon('message',20)+'استفسر عن القطعة</a></div></dialog>'

 def category(g):
  im=representative(g)
  return '<a class="department" href="'+pageurl(g)+'"><div class="department-photo"><img src="'+im['src']+'" alt="" width="'+str(im['width'])+'" height="'+str(im['height'])+'" loading="lazy" decoding="async"></div><div class="department-caption"><h3>'+esc(g['name'])+'</h3><span>استعرض المجموعة</span></div><span class="department-corner" aria-hidden="true">'+icon('zoom',16)+'</span></a>'

 def footer():
  base=oldfooter().split('<a class="floating-contact"')[0]
  base=base.replace('</div></footer>','<div class="site-credit" style="margin-top:18px;padding-top:16px;border-top:1px solid #ffffff14;text-align:center;font-size:12px;line-height:1.8;color:#8d9ba4"><span>صُنع بواسطة </span><a href="https://msharycode.github.io/" target="_blank" rel="noopener noreferrer" style="color:#ffed00;font-weight:600;text-decoration:underline;text-underline-offset:3px">مشاري</a></div></div></footer>')
  # The same control works on desktop and mobile, without a fixed full-width bar.
  menu='<div class="contact-orbit" data-contact-orbit><button class="contact-orbit-toggle" aria-label="خيارات التواصل" aria-expanded="false" aria-controls="contact-orbit-menu"><span class="contact-orbit-icon">'+icon('message',28)+'</span><span class="contact-orbit-close">'+icon('close',25)+'</span></button><div class="contact-orbit-menu" id="contact-orbit-menu" inert><a class="contact-orbit-action whatsapp" href="'+esc(wa())+'" target="_blank" rel="noopener noreferrer" aria-label="تواصل عبر واتساب">'+icon('message',24)+'<span>واتساب</span></a><a class="contact-orbit-action telephone" href="tel:+966567365718" aria-label="اتصال بالشركة">'+icon('phone',23)+'<span>اتصال</span></a></div></div><button class="site-back" type="button" aria-label="العودة إلى الصفحة السابقة" title="العودة إلى الصفحة السابقة" data-site-back><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12h15m-6-6 6 6-6 6"/></svg></button>'
  return base+menu

 def write(path,title,description,body,active='home',schema=None):
  if path=='contact':body+=branches()
  # Catalog navigation is handled in place; previous-page control floats below.
  oldwrite(path,title,description,body,active,schema)
  target=DIST/path/'index.html' if path else DIST/'index.html'
  s=target.read_text().replace('<link rel="stylesheet" href="/styles.css">','<link rel="stylesheet" href="/styles.css"><link rel="stylesheet" href="/experience.css"><link rel="stylesheet" href="/refinements.css"><link rel="stylesheet" href="/catalog-hub.css">').replace('<script src="/app.js" defer></script>','<script src="/app.js" defer></script><script type="module" src="/movement.js"></script>')
  if path=='products' or path.startswith('products/'):s=s.replace('</head>','<script type="module" src="/catalog.js"></script></head>')
  s=s.replace('<body>','<body class="'+('is-home' if not path else 'is-inner')+'">')
  s=s.replace('</body>',phone_dialog()+'</body>')
  target.write_text(s)

 def brandstrip():
  brands=[('p15-x723','MAN'),('p15-x724','Actros'),('p15-x725','Volvo'),('p15-x726','BPW'),('p15-x727','SAF Holland')]
  sequence=''.join('<div class="brand-cell"><img src="/assets/brand/'+key+'.webp" width="180" height="75" alt="'+label+'" loading="eager" decoding="sync" draggable="false"></div>' for key,label in brands)
  return '<section class="brand-ribbon" aria-label="علامات الشاحنات والمقطورات"><div class="container ribbon-header"><div><span class="eyebrow">قطع للشاحنات والمقطورات</span><h2>أسماء تعرفها على الطريق.</h2></div></div><div class="brand-marquee"><div class="brand-track"><div class="brand-sequence">'+sequence+'</div><div class="brand-sequence" aria-hidden="true">'+sequence+'</div></div></div></section>'

 def branches():
  return branch_section(ns)

 def home():
  hero='<section class="engine-hero"><div class="hero-blueprint" aria-hidden="true"></div><div class="hero-road-photo"><picture><source media="(max-width:600px)" srcset="/assets/truck-on-road-small.webp"><img src="/assets/truck-on-road.webp" alt="شاحنة ومقطورة من كتالوج اتحاد النظم التجارية" width="1200" height="1695" fetchpriority="high"></picture></div><div class="container engine-hero-content"><div class="hero-identity" data-hero-enter><span class="eyebrow">أهلًا بك في اتحاد النظم التجارية</span><h1>جودة تثق بها.<br><span>على الطريق.</span></h1><p>من رأس الشاحنة إلى آخر المقطورة.<br>قطع غيار، هيدروليك، وصيانة تفهم احتياجك.</p><form class="hero-search" action="/products/"><label for="hero-query">ابحث عن قطعتك</label><div>'+icon('search',24)+'<input id="hero-query" name="q" type="search" placeholder="مضخات، فحمات، فلاتر…" autocomplete="off"><button type="submit" aria-label="ابحث في قطع الغيار">بحث</button></div></form><div class="hero-shortcuts"><a href="/products/?family=hydraulic">الهيدروليك</a><a href="/products/?family=brakes">الفرامل</a><a href="/products/?family=trailer">المقطورات</a><a href="/products/">كل القطع</a></div></div><div class="hero-visual-code" aria-hidden="true"><span>RT / SPARE PART</span><span>TRUCKS + TRAILERS</span><i></i></div><div class="hero-proof" data-hero-enter><span><strong>2009</strong>بداية الرحلة</span><span><strong>5</strong>فروع في المملكة</span><span class="hero-proof-text">بيع بالجملة<br>والتجزئة</span></div></div></section>'
  film='<section class="film-section" id="company-film"><div class="container film-grid"><div class="film-copy" data-reveal><span class="eyebrow">نبذة عن شركتنا</span><h2>تعرّف على شركة <br>اتحاد النظم التجارية</h2><p>تعرّف على قطع غيار الشاحنات والمقطورات وخدمات الصيانة التي نقدمها، وشاهد كيف نخدم أعمالك على الطريق.</p><span class="film-time">'+icon('clock',18)+' مدة الفيديو <b dir="ltr">00:52</b></span></div><div class="film-screen" data-reveal><div class="video-wrap" data-video="/assets/company-film-v6.mp4" data-poster="/assets/company-film-v6-poster.webp"><img src="/assets/company-film-v6-poster.webp" width="1280" height="720" alt="الفيديو التعريفي لاتحاد النظم التجارية، شاحنة ومقطورة وشعار الشركة" loading="lazy" decoding="async"><button class="play-film" data-play-film aria-label="شغّل الفيديو التعريفي، 52 ثانية"><span class="play-circle">'+icon('play',30)+'</span><span class="play-label">شاهد الفيديو</span></button></div></div></div></section>'
  departments=family_cards(dict(ns,FAMILIES=FAMILIES),groups)
  chosen=[]
  for gid in ['g01','g02','g03','g04','g05','g11','g12','g14','g19','g21','g28','g30']:
   g=next(x for x in C if x['id']==gid);im=representative(g);chosen.append(next(a for a in records if a['id']==im['id']))
  parts='<section class="parts-showcase soft"><div class="container"><div class="section-top" data-reveal><div><span class="eyebrow">من كتالوجنا</span><h2>تعرّف على القطعة.<br>قبل التواصل.</h2><p>اسم واضح ووصف مختصر. اضغط القطعة لعرضها بحجم أكبر.</p></div><a href="/products/" class="btn btn-yellow">تصفح جميع القطع</a></div><div class="parts-shelf">'+''.join(product_card(a) for a in chosen)+'</div><div class="browse-banner"><div><h3>قطعتك ما ظهرت هنا؟</h3><p>استعرض كامل الصور في الكتالوج، وابحث داخل الثلاثين قسمًا.</p></div>'+button('افتح كتالوج القطع','/products/','dark','search')+'</div></div></section>'
  services='<section class="services-experience"><div class="container"><div class="section-top" data-reveal><div><span class="eyebrow">أكثر من قطع غيار</span><h2>خدمة تكمّل القطعة.</h2><p>للشاحنات والمقطورات والمعدات وأنظمة الهيدروليك.</p></div>'+button('كل خدمات الصيانة','/services/','outline')+'</div><div class="service-experience-grid"><a class="service-feature" href="/services/"><img src="/assets/services/p35-x1908.webp" width="500" height="375" alt="شاحنة قلاب من صور الصيانة بالكتالوج" loading="lazy"><div><span>خدمات الشركة</span><h3>صيانة الشاحنات<br>والمقطورات والمعدات.</h3></div></a><div class="service-feature-list"><a href="/services/">'+icon('hydraulic',32)+'<div><h3>أنظمة الهيدروليك</h3><p>المضخات والبساتم وأنظمة الرفع.</p></div></a><a href="/services/">'+icon('truck',32)+'<div><h3>الشاحنات والمقطورات</h3><p>تواصل معنا بشأن احتياج الصيانة.</p></div></a><a href="/services/">'+icon('tool',32)+'<div><h3>المعدات والآليات</h3><p>المعدات الثقيلة والمركبات النوعية.</p></div></a></div></div></div></section>'
  write('','اتحاد النظم التجارية | قطع غيار الشاحنات والمقطورات','كتالوج قطع الشاحنات والمقطورات والهيدروليك. ابحث عن قطعتك وتواصل مع اتحاد النظم التجارية وفروعها ومناديبها في المملكة.',hero+film+brandstrip()+departments+parts+services+branches()+oldcontactstrip()+dialog())

 def catalog_page(initial=None):
  body=render_catalog(dict(ns,FAMILIES=FAMILIES),records,groups,product_card,dialog,initial)
  path='products/'+initial['slug'] if initial else 'products'
  title=(initial['name'] if initial else 'كتالوج قطع الغيار')+' | اتحاد النظم التجارية'
  write(path,title,'تصفح قطع الشاحنات والمقطورات وابحث وصفّ النتائج وتنقل بين جميع الأقسام من كتالوج واحد.',body,'products')

 def product_pages():
  for g in C:catalog_page(g)

 # Shared functions are resolved by the original builder at generation time.
 ns.update(write=write,footer=footer,category=category,brandstrip=brandstrip,branches=branches,home=home,catalog_page=catalog_page,product_pages=product_pages)
