"""Build a browser-local name review page; it never writes to the live catalog."""

import shutil


def build_review(root, dist, base):
    target = dist / 'review'
    target.mkdir(exist_ok=True)
    document = '''<!doctype html><html lang="ar" dir="rtl"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#101820"><meta name="robots" content="noindex,nofollow">
<title>مراجعة أسماء القطع | اتحاد النظم التجارية</title>
<link rel="canonical" href="__BASE__/review/"><link rel="icon" href="/assets/favicon.png">
<link rel="preload" href="/assets/fonts/thmanyah-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/styles.css"><link rel="stylesheet" href="/review.css">
<script type="module" src="/review.js"></script></head>
<body class="review-page"><header class="review-header"><div class="review-header-inner">
<a class="review-brand" href="/" aria-label="العودة إلى موقع اتحاد النظم التجارية"><img src="/assets/brand/rt.webp" width="490" height="120" alt="اتحاد النظم التجارية"></a>
<div class="review-save-box"><span id="review-save-status" class="review-save-status" role="status" aria-live="polite">جارٍ فتح المراجعة…</span><span class="review-last-saved" id="review-last-saved"></span></div>
</div></header><main class="review-main"><section class="review-intro">
<a class="review-back" href="/">العودة إلى الموقع</a><h1>راجع أسماء القطع.</h1>
<p>عدّل الاسم أسفل الصورة. كل تعديل يُحفظ تلقائيًا على هذا الجهاز؛ يمكنك إغلاق الصفحة والعودة لإكمال المراجعة من نفس المتصفح.</p>
<details class="review-help"><summary>كيف أحفظ المراجعة وأرسلها؟</summary>
<p>عند الانتهاء، اضغط <strong>تنزيل التعديلات</strong> وأرسل الملف إلى مشاري. تبقى الأسماء في الموقع كما هي حتى مراجعة الملف وتطبيقه.</p>
<p>الحفظ التلقائي مرتبط بهذا الجهاز والمتصفح. <strong>مسح بيانات المتصفح أو استخدام التصفح الخاص قد يفقد المسودة.</strong> نزّل نسخة احتياطية للاحتفاظ بها أو لنقل المراجعة إلى جهاز آخر، ثم استعدها من الملف.</p>
<div class="review-backup-tools"><button type="button" class="review-secondary" id="review-backup">تنزيل نسخة احتياطية</button><label class="review-field">استعادة نسخة احتياطية<input class="review-file" id="review-restore" type="file" accept="application/json,.json"></label></div>
</details></section>
<div id="review-save-warning" class="review-warning" role="alert" hidden><div id="review-save-warning-text"></div><button type="button" id="review-retry">إعادة محاولة الحفظ</button></div>
<p id="review-message" class="review-message" role="status" aria-live="polite"></p>
<div id="review-loading" class="review-loading" role="status">جارٍ تحميل صور القطع والمسودة المحفوظة…</div>
<section id="review-controls" class="review-tools" aria-label="تصفية صور المراجعة" hidden><div class="review-tools-row">
<label class="review-field" for="review-search">ابحث عن اسم<input id="review-search" type="search" placeholder="الاسم الحالي أو الاسم الذي كتبته…" maxlength="160" autocomplete="off"></label>
<label class="review-field" for="review-group">القسم<select id="review-group"><option value="all">كل الأقسام</option></select></label></div>
<div class="review-tools-bottom"><label class="review-only-label"><input id="review-only-edited" type="checkbox">عرض الأسماء المعدلة فقط</label><p class="review-result-count" id="review-result-count"></p></div></section>
<section id="review-list" class="review-grid" aria-label="صور القطع وأسماؤها"></section><p id="review-empty" class="review-empty" hidden>لا توجد صور مطابقة. غيّر البحث أو القسم.</p>
<noscript><p class="review-warning">فعّل JavaScript لاستخدام الحفظ التلقائي ومراجعة أسماء القطع.</p></noscript>
</main><div class="review-bottom"><div class="review-bottom-inner"><div class="review-progress"><strong id="review-changed-count">٠</strong><span>اسم معدّل</span></div><button class="review-download" id="review-download" type="button" disabled>تنزيل التعديلات</button></div></div>
<dialog id="review-image-dialog" class="review-image-dialog" aria-labelledby="review-image-title"><header><h2 id="review-image-title"></h2><button type="button" class="review-close" id="review-close-image">إغلاق الصورة</button></header><img id="review-image" alt=""></dialog>
</body></html>'''
    (target / 'index.html').write_text(document.replace('__BASE__', base))
    shutil.copyfile(root / 'src/review.css', dist / 'review.css')
