import {t, locale} from './i18n.js';
import {createSearch} from './search-core.js';
import {animate} from 'motion/mini';
import {sitePath} from './site-path.js';
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const root=$('#catalog-results');
if(root)start().catch(()=>{const note=document.createElement('p');note.className='catalog-note';note.textContent=t('تعذر تحميل البحث. أعد تحميل الصفحة للمحاولة مجددًا.',"Search could not load. Reload the page to try again.");root.before(note);$('[data-load-more]').hidden=true});
async function start(){
 const response=await fetch(sitePath('/catalog-data.json')+'?v=20261215-en2');if(!response.ok)throw Error('catalog');const data=await response.json(),find=createSearch(data.items),groups=new Map(data.groups.map(g=>[g.id,g]));
 const search=$('#parts-search'),hub=$('.catalog-hub'),tabs=$('.catalog-section-rail');let timer;
 const families=new Map($$('[data-family]').map(b=>[b.dataset.family,b.dataset.familyLabel||b.textContent.trim()]));
 const state={q:'',family:'all',group:'all',sort:'catalog',limit:24};
 function readURL(initial=false){const p=new URLSearchParams(location.search);state.q=p.get('q')||'';state.family=families.has(p.get('family'))?p.get('family'):'all';const id=p.get('group')||(initial?$('.catalog-app').dataset.initialGroup:null);state.group=groups.has(id)?id:'all';state.sort=p.get('sort')==='name'?'name':'catalog';state.limit=24;search.value=state.q;$('#catalog-sort').value=state.sort}
 function url(){const p=new URLSearchParams();if(state.q)p.set('q',state.q);if(state.family!=='all')p.set('family',state.family);if(state.group!=='all')p.set('group',state.group);if(state.sort!=='catalog')p.set('sort',state.sort);return sitePath('/products/')+(p.size?'?'+p:'')}
 function commit(push=true){const target=url();if(target===location.pathname+location.search)return;const depth=history.state?.rtCatalogDepth||0;history[push?'pushState':'replaceState']({...history.state,rtCatalog:true,rtCatalogDepth:depth+(push?1:0)},'',target);window.dispatchEvent(new Event('site-navigation'))}
 const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const zoom='<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="10" cy="10" r="6"/><path d="m15 15 5 5M10 7v6M7 10h6"/></svg>';
 function card(a){const attrs=' data-product-image data-src="'+esc(a.src)+'" data-title="'+esc(a.title)+'" data-description="'+esc(a.description)+'" data-ref="'+esc(a.ref)+'" data-contact="'+esc(a.contact)+'"';return '<article class="catalog-product"><button type="button" class="catalog-product-open"'+attrs+' aria-label="'+esc(t('عرض تفاصيل ','View ')+a.title+t('، ',', ')+a.ref)+'"><span class="catalog-product-picture"><img src="'+esc(a.src)+'" alt="'+esc(a.title)+'" width="'+a.width+'" height="'+a.height+'" loading="lazy" decoding="async"><span class="catalog-product-zoom" aria-hidden="true">'+zoom+'</span></span><span class="catalog-product-copy"><strong class="catalog-product-name">'+esc(a.title)+'</strong><span class="catalog-product-summary">'+esc(a.description)+'</span></span></button></article>'}

 function matching(){const rows=find(state.q).filter(a=>(state.family==='all'||a.family===state.family)&&(state.group==='all'||a.groupId===state.group));if(state.sort==='name')rows.sort((a,b)=>a.title.localeCompare(b.title,locale));return rows}
 function centerTab(){const active=tabs.querySelector('[aria-pressed=true]');if(!active)return;const a=active.getBoundingClientRect(),r=tabs.getBoundingClientRect();if(a.left<r.left||a.right>r.right)tabs.scrollBy({left:a.left+a.width/2-r.left-r.width/2,behavior:'instant'})}
 function revealResults(){requestAnimationFrame(()=>{const top=$('.catalog-result-heading').getBoundingClientRect().top,edge=hub.getBoundingClientRect().bottom+15;if(top<edge||top>innerHeight-100)window.scrollBy({top:top-edge,behavior:'instant'})})}
 function render(append=false){
  $('.catalog-app').classList.toggle('has-selected-group',state.group!=='all');
  const items=matching(),visible=items.slice(0,state.limit),previous=append?root.children.length:0;
  const markup=visible.slice(previous).map(card).join('');if(append)root.insertAdjacentHTML('beforeend',markup);else root.innerHTML=markup;
  const title=state.group!=='all'?groups.get(state.group).name:state.family!=='all'?families.get(state.family):state.q?t('نتائج البحث',"Search results"):t('كل قطع الغيار',"All spare parts");
  $('[data-catalog-title]').textContent=title;document.title=title+t(' | اتحاد النظم التجارية'," | RT SPARE PART");search.placeholder=state.group!=='all'?t('ابحث داخل ',"Search in ")+groups.get(state.group).name+'…':t('اسم القطعة أو وصفها…',"Part name or description\u2026");
  $('[data-catalog-count]').textContent=t('عدد الصور: ',"Images: ")+items.length;$('[data-page-progress]').textContent=t('عرض ',"Showing ")+visible.length+t(' من '," of ")+items.length;
  $('[data-load-more]').hidden=visible.length>=items.length;$('[data-page-progress]').hidden=items.length===0;$('[data-catalog-empty]').hidden=items.length!==0;
  $('[data-reset-query]').hidden=!state.q;$('[data-clear-filters]').hidden=!state.q&&state.family==='all'&&state.group==='all';
  $$('[data-family]').forEach(b=>{const active=b.dataset.family===state.family;b.setAttribute('aria-pressed',String(active));b.classList.toggle('is-active',active)});
  $$('[data-group]').forEach(b=>{const active=b.dataset.group===state.group;b.setAttribute('aria-pressed',String(active));b.classList.toggle('is-active',active);});
  const active=$('[data-active-filters]');active.replaceChildren();
  for(const [key,label] of [['q',state.q],['family',state.family!=='all'?families.get(state.family):'']]){if(!label)continue;const b=document.createElement('button');b.type='button';b.textContent=label+' ×';b.setAttribute('aria-label',t('إزالة ',"Remove ")+label);b.onclick=()=>{state[key]=key==='q'?'':'all';search.value=state.q;state.limit=24;commit();render()};active.append(b)}
  const filterCount=$('[data-filter-count]');filterCount.hidden=state.family==='all';filterCount.textContent=state.family==='all'?'':'1';

  centerTab();if(!matchMedia('(prefers-reduced-motion: reduce)').matches)[...root.children].slice(previous,previous+8).forEach((c,i)=>animate(c,{opacity:[.85,1],transform:['translateY(7px)','translateY(0px)']},{duration:.18,delay:i*.01,ease:[.22,1,.36,1]}));
 }
 function chooseGroup(id){setSections(false);clearTimeout(timer);state.group=groups.has(id)?id:'all';if(state.group!=='all'&&state.family!=='all'&&groups.get(id).family!==state.family)state.family='all';state.q='';search.value='';state.limit=24;commit();render();if(sidebar.classList.contains('is-open'))setFilters(false);revealResults()}
 search.addEventListener('input',()=>{clearTimeout(timer);timer=setTimeout(()=>{state.q=search.value.trim();state.limit=24;commit(false);render()},100)});
 $('[data-reset-query]').onclick=()=>{clearTimeout(timer);search.value='';state.q='';state.limit=24;commit();render();search.focus()};
 $$('[data-group]').forEach(b=>b.addEventListener('click',()=>chooseGroup(b.dataset.group)));
 $$('[data-family]').forEach(b=>b.addEventListener('click',()=>{clearTimeout(timer);state.family=b.dataset.family;state.group='all';state.limit=24;commit();render();revealResults()}));
 document.addEventListener('click',e=>{const a=e.target.closest('.catalog-app a[href^="'+sitePath('/products/?group=')+'"]');if(!a||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;e.preventDefault();chooseGroup(new URL(a.href).searchParams.get('group'))});
 $('#catalog-sort').onchange=e=>{state.sort=e.target.value;commit(false);render()};$('[data-load-more]').onclick=()=>{state.limit+=24;render(true)};
 $('[data-clear-filters]').onclick=()=>{clearTimeout(timer);Object.assign(state,{q:'',family:'all',group:'all',limit:24});search.value='';commit();render();revealResults()};
 $('[data-search-all]').onclick=()=>{state.family='all';state.group='all';state.limit=24;commit();render();revealResults()};
 const sectionsToggle=$('[data-sections-toggle]');function setSections(expanded){tabs.classList.toggle('is-expanded',expanded);sectionsToggle.setAttribute('aria-expanded',String(expanded));sectionsToggle.setAttribute('aria-label',expanded?t('طي قائمة الأقسام',"Collapse categories"):t('عرض جميع الأقسام',"Show all categories"));sectionsToggle.title=expanded?t('طي قائمة الأقسام',"Collapse categories"):t('عرض جميع الأقسام',"Show all categories")}sectionsToggle.onclick=()=>setSections(sectionsToggle.getAttribute('aria-expanded')!=='true');
 const sidebar=$('#catalog-filters'),scrim=$('[data-filter-scrim]'),open=$('[data-open-filters]'),close=$('[data-close-filters]');let overflow='';
 function setFilters(show){sidebar.classList.toggle('is-open',show);sidebar.inert=!show;sidebar.setAttribute('aria-hidden',String(!show));scrim.hidden=!show;open.setAttribute('aria-expanded',String(show));if(show){overflow=document.body.style.overflow;document.body.style.overflow='hidden';sidebar.setAttribute('role','dialog');sidebar.setAttribute('aria-modal','true');sidebar.setAttribute('aria-label',t('فلترة القطع',"Filter parts"));close.focus()}else{document.body.style.overflow=overflow;sidebar.removeAttribute('role');sidebar.removeAttribute('aria-modal');open.focus()}}
 open.onclick=()=>setFilters(true);close.onclick=()=>setFilters(false);$('[data-apply-filters]').onclick=()=>setFilters(false);scrim.onclick=()=>setFilters(false);
 document.addEventListener('keydown',e=>{if(!sidebar.classList.contains('is-open'))return;if(e.key==='Escape'){setFilters(false);return}if(e.key==='Tab'){const nodes=[...sidebar.querySelectorAll('button:not([hidden]),input,a[href]')].filter(e=>e.getClientRects().length),first=nodes[0],last=nodes.at(-1);if(e.shiftKey&&document.activeElement===first){e.preventDefault();last.focus()}else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first.focus()}}});
 window.addEventListener('popstate',()=>{clearTimeout(timer);if(sidebar.classList.contains('is-open'))setFilters(false);readURL();render();revealResults();window.dispatchEvent(new Event('site-navigation'))});
 const pendingQuery=search.value.trim();readURL(true);if(pendingQuery){state.q=pendingQuery;search.value=pendingQuery}commit(false);history.replaceState({...history.state,rtCatalog:true,rtCatalogDepth:history.state?.rtCatalogDepth||0},'',location.href);render();root.dataset.ready='true';
}
