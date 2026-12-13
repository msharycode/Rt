import html
from branch_map import render_branch_map

def navigation(path,title):
    fallback='/products/' if path.startswith('products/') else '/'
    catalog='<a href="/products/" data-return-catalog>كتالوج القطع</a>' if path.startswith('products/') else ''
    return '<nav class="local-navigation" aria-label="التنقل داخل الموقع"><div class="container"><button type="button" data-local-back data-fallback="'+fallback+'">رجوع</button><span class="local-nav-divider"></span><a href="/">الرئيسية</a>'+catalog+'<span class="local-nav-current">'+html.escape(title.split(' | ')[0])+'</span></div></nav>'

def phone_dialog():
    return '<dialog class="phone-dialog" id="phone-dialog" aria-labelledby="phone-dialog-title"><div class="dialog-top"><h2 id="phone-dialog-title">اتصل بنا</h2><button class="icon-btn" data-close-phone aria-label="إغلاق رقم الاتصال">×</button></div><div class="phone-dialog-body"><p>رقم التواصل مع اتحاد النظم التجارية</p><a class="phone-dialog-number" href="tel:+966567365718" data-native-call dir="ltr">+966 56 736 5718</a><div class="actions"><button type="button" class="btn btn-yellow" data-copy-phone>نسخ الرقم</button><a class="btn btn-outline" href="tel:+966567365718" data-native-call>فتح تطبيق الاتصال</a></div><p class="phone-copy-status" data-phone-status aria-live="polite"></p></div></dialog>'

def branch_section(ns):
    wa=ns['wa'];icon=ns['icon'];button=ns['button'];root=ns['ROOT']
    shape,detail=render_branch_map(root,wa)
    cities=''.join('<button type="button" class="coverage-city'+(' is-selected' if city=='الرياض' else '')+'" data-branch-city="'+city+'" aria-pressed="'+('true' if city=='الرياض' else 'false')+'">'+icon('pin',23)+'<strong>'+city+'</strong><span>استعرض الفرع</span></button>' for city in ns['CITIES'])
    reps='<div class="representatives-panel" data-reveal><div class="representatives-art" aria-hidden="true"><svg viewBox="0 0 340 180" fill="none"><path d="M25 139h285M80 45h130v90H80zM210 81h46l37 37v17h-83" stroke="currentColor" stroke-width="2"/><circle cx="122" cy="138" r="19" fill="#11181b" stroke="currentColor" stroke-width="2"/><circle cx="254" cy="138" r="19" fill="#11181b" stroke="currentColor" stroke-width="2"/><path d="M36 61h30M20 80h46M43 99h23M224 92h25l18 19h-43z" stroke="currentColor" stroke-width="2"/></svg></div><div><span class="eyebrow">مبيعات وتوزيع حول المملكة</span><h3>مناديبنا أقرب إلى أعمالك.</h3><p>مناديب للمبيعات والتوزيع في مدن المملكة. أخبرنا بمنطقتك واحتياجك لتنسيق التواصل مع المندوب المناسب.</p></div>'+button('تواصل مع المبيعات',wa('مندوب المبيعات والتوزيع في منطقتي'),'yellow','message',True)+'</div>'
    return '<section class="coverage-section" id="branches" data-branch-section><div class="container"><div class="coverage-map-layout"><div class="coverage-heading" data-reveal><span class="eyebrow">الفروع والمناديب</span><h2>فروعنا على الخريطة.<br><span>ومناديبنا حولك.</span></h2><p>اختر إحدى المدن على الخريطة للتواصل بشأن الفرع. مناديب المبيعات والتوزيع يغطون مدن المملكة.</p>'+detail+'</div>'+shape+'</div><div class="coverage-cities">'+cities+'</div>'+reps+'</div></section>'
