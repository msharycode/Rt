import csv

def load_details(root,catalog):
    with (root/'content/product-details.tsv').open() as f:
        rows=list(csv.DictReader(f,delimiter='\t'))
    result={r['id']:r for r in rows}
    expected={im['id'] for group in catalog for im in group['images']}
    assert len(result)==len(rows) and set(result)==expected,'Every catalog reference requires one editorial record'
    assert all(r['title'].strip() and r['description'].strip() for r in rows)
    return result

def product_card(a,esc,icon):
    attributes=' data-product-image data-src="'+a['src']+'" data-title="'+esc(a['title'])+'" data-description="'+esc(a['description'])+'" data-ref="'+a['ref']+'" data-contact="'+esc(a['contact'])+'"'
    return '<article class="catalog-product"><button type="button" class="catalog-product-open"'+attributes+' aria-label="عرض تفاصيل '+esc(a['title'])+'، '+a['ref']+'"><span class="catalog-product-picture"><img src="'+a['src']+'" alt="'+esc(a['title'])+'" width="'+str(a['width'])+'" height="'+str(a['height'])+'" loading="lazy" decoding="async"><span class="catalog-product-zoom" aria-hidden="true">'+icon('zoom',18)+'</span></span><span class="catalog-product-copy"><strong class="catalog-product-name">'+esc(a['title'])+'</strong><span class="catalog-product-summary">'+esc(a['description'])+'</span></span></button></article>'

def family_cards(ns,groups):
    families=ns['FAMILIES'];esc=ns['esc']
    artwork={
      'hydraulic':('p08-x310','p11-x494','مضخات وبساتم وخزانات وتحكم'),
      'brakes':('p15-x730','p19-x950','فحمات ودسكات وكليبرات وملحقاتها'),
      'suspension':('p14-x662','p24-x1241','منافخ ومساعدات وأذرعة وجلب'),
      'filters':('p22-x1132','p22-x1127','فلاتر هواء بأشكال متعددة'),
      'body':('p31-x1684','p27-x1419','خزانات وزجاج وعادم وتجهيزات'),
      'trailer':('p33-x1792','p30-x1619','أرجل وراحة جر ووصلات وملحقات')
    }
    pictures={im['id']:im for g in ns['C'] for im in g['images']}
    cards=[]
    for key,name in families:
        if key=='all':continue
        first,second,summary=artwork[key];a=pictures[first];b=pictures[second]
        count=sum(g['family']==key for g in groups)
        count_label='قسم واحد' if count==1 else 'قسمان' if count==2 else str(count)+' أقسام'
        image=lambda im,klass:'<img class="'+klass+'" src="'+im['src']+'" alt="" width="'+str(im['width'])+'" height="'+str(im['height'])+'" loading="lazy" decoding="async">'
        cards.append('<a class="family-card" href="/products/?family='+key+'"><span class="family-card-art">'+image(a,'family-main-image')+image(b,'family-second-image')+'</span><span class="family-card-copy"><span class="family-card-count">'+count_label+'</span><h3>'+esc(name)+'</h3><p>'+summary+'</p></span></a>')
    return '<section class="department-section family-overview"><div class="container"><div class="section-top"><div><span class="eyebrow">ابدأ من احتياجك</span><h2>اختر مجموعة القطع.</h2></div><a class="btn btn-dark" href="/products/">كل قطع الغيار</a></div><div class="family-card-grid">'+''.join(cards)+'</div></div></section>'
