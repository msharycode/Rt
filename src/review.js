import {sitePath} from './site-path.js';
import {openReviewStore, changedItems, validateSnapshot, STORAGE_KEY, RECOVERY_KEY} from './review-store.js';

const $ = selector => document.querySelector(selector);
const list = $('#review-list');
const number = value => new Intl.NumberFormat('ar-SA').format(value);
let store, data, scrollTimer, restoring = true;
const normalize = value => value.normalize('NFKD').replace(/[\u064b-\u065f\u0640]/g, '').replace(/[أإآ]/g, 'ا').replace(/ى/g, 'ي').toLowerCase();

function announce(message) { $('#review-message').textContent = message; }

function showSavedState() {
  const {saved, message} = store.status;
  const status = $('#review-save-status');
  status.textContent = saved ? 'تم الحفظ على هذا الجهاز' : 'يوجد تعديل غير محفوظ';
  status.dataset.state = saved ? 'saved' : 'error';
  $('#review-save-warning').hidden = !message;
  $('#review-save-warning-text').textContent = message;
  $('#review-retry').hidden = saved;
  const changed = changedItems(store.snapshot, data.items);
  $('#review-changed-count').textContent = number(changed.length);
  $('#review-download').disabled = changed.length === 0;
  $('#review-last-saved').textContent = saved && changed.length ? 'آخر تعديل: ' + new Intl.DateTimeFormat('ar-SA', {hour: 'numeric', minute: '2-digit'}).format(Math.max(...Object.values(store.snapshot.entries).map(row => row.updatedAt))) : '';
}

function rememberView() {
  if (!store || restoring) return;
  store.setView({group: $('#review-group').value, query: $('#review-search').value, onlyEdited: $('#review-only-edited').checked, scrollY: window.scrollY});
  showSavedState();
}

function card(item, index) {
  const entry = store.snapshot.entries[item.id];
  const wrapper = document.createElement('article');
  wrapper.className = 'review-card';
  wrapper.id = 'review-' + item.id;
  wrapper.dataset.id = item.id;
  const photo = document.createElement('button');
  photo.type = 'button'; photo.className = 'review-photo'; photo.setAttribute('aria-label', 'تكبير صورة ' + item.title + '، ' + number(index + 1));
  const image = document.createElement('img');
  image.src = item.src; image.alt = item.title; image.width = item.width; image.height = item.height; image.loading = 'lazy'; image.decoding = 'async';
  photo.append(image);
  photo.addEventListener('click', () => {
    $('#review-image').src = item.src;
    $('#review-image').alt = item.title;
    $('#review-image-title').textContent = item.title;
    $('#review-image-dialog').showModal();
  });
  const info = document.createElement('div'); info.className = 'review-card-info';
  const group = document.createElement('p'); group.className = 'review-card-group'; group.textContent = item.group;
  const original = document.createElement('p'); original.className = 'review-original'; original.textContent = 'الاسم الحالي: ' + item.title;
  const label = document.createElement('label'); label.htmlFor = 'name-' + item.id; label.textContent = 'الاسم الصحيح';
  const input = document.createElement('input'); input.id = label.htmlFor; input.type = 'text'; input.maxLength = 160; input.autocomplete = 'off'; input.value = entry?.title ?? item.title;
  input.setAttribute('aria-label', 'الاسم الصحيح للصورة ' + number(index + 1) + ': ' + item.title);
  const bottom = document.createElement('div'); bottom.className = 'review-card-bottom';
  const state = document.createElement('span'); state.className = 'review-card-state';
  const undo = document.createElement('button'); undo.type = 'button'; undo.className = 'review-undo'; undo.textContent = 'استعادة الاسم الحالي';
  function update() {
    const edited = input.value.trim() !== item.title.trim();
    wrapper.classList.toggle('is-edited', edited);
    wrapper.classList.toggle('is-empty', !input.value.trim());
    input.setAttribute('aria-invalid', String(!input.value.trim()));
    state.textContent = !input.value.trim() ? 'أكمل الاسم قبل إرسال التعديلات' : edited ? 'تم تعديل الاسم' : 'لم يتغير الاسم';
    undo.hidden = input.value === item.title;
  }
  input.addEventListener('input', () => { store.setTitle(item.id, input.value); update(); showSavedState(); });
  undo.addEventListener('click', () => { input.value = item.title; store.setTitle(item.id, item.title); update(); showSavedState(); input.focus(); });
  bottom.append(state, undo); info.append(group, original, label, input, bottom);
  if (entry && entry.originalTitle !== item.title && input.value.trim() !== item.title.trim()) {
    const conflict = document.createElement('p'); conflict.className = 'review-conflict'; conflict.textContent = 'تغيّر الاسم المنشور منذ بدء المراجعة؛ تأكد من تعديلك.'; info.append(conflict);
  }
  wrapper.append(photo, info); update();
  return wrapper;
}

function render() {
  const group = $('#review-group').value;
  const query = normalize($('#review-search').value.trim());
  const changed = new Set(changedItems(store.snapshot, data.items).map(item => item.id));
  const fragment = document.createDocumentFragment();
  let shown = 0;
  data.items.forEach((item, index) => {
    const title = store.snapshot.entries[item.id]?.title || '';
    if (group !== 'all' && item.groupId !== group) return;
    if ($('#review-only-edited').checked && !changed.has(item.id)) return;
    if (query && !normalize(item.title + ' ' + title + ' ' + item.group).includes(query)) return;
    fragment.append(card(item, index)); shown++;
  });
  list.replaceChildren(fragment);
  $('#review-result-count').textContent = 'عرض ' + number(shown) + ' من ' + number(data.items.length) + ' صورة';
  $('#review-empty').hidden = shown !== 0;
  showSavedState();
}

function download(purpose) {
  const snapshot = store.exportSnapshot(purpose);
  if (purpose === 'review' && snapshot.changes.some(change => !change.title)) {
    announce('يوجد اسم فارغ. أكمله أولًا، أو نزّل نسخة احتياطية لمتابعته لاحقًا.'); return;
  }
  const blob = new Blob([JSON.stringify(snapshot, null, 2)], {type: 'application/json;charset=utf-8'});
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url; link.download = (purpose === 'backup' ? 'RT-Names-Backup-' : 'RT-Name-Corrections-') + new Date().toISOString().slice(0, 10) + '.json';
  document.body.append(link); link.click(); link.remove(); setTimeout(() => URL.revokeObjectURL(url), 30000);
  announce(purpose === 'backup' ? 'بدأ تنزيل النسخة الاحتياطية. احتفظ بها لاستعادة المراجعة على أي جهاز.' : 'بدأ تنزيل ملف التعديلات. أرسله إلى مشاري لمراجعته وتطبيقه على الموقع.');
}

async function start() {
  const response = await fetch(sitePath('/catalog-data.json'));
  if (!response.ok) throw new Error('تعذر تحميل صور الكتالوج. أعد تحميل الصفحة.');
  data = await response.json();
  let storage;
  try { storage = window.localStorage; }
  catch { storage = {getItem() {throw new Error('الحفظ غير متاح في هذا المتصفح.');}, setItem() {throw new Error('Storage unavailable');}}; }
  store = openReviewStore(storage, data.items);
  for (const group of data.groups) {
    const option = document.createElement('option'); option.value = group.id; option.textContent = group.name; $('#review-group').append(option);
  }
  const view = store.snapshot.view;
  if (data.groups.some(group => group.id === view.group)) $('#review-group').value = view.group;
  $('#review-search').value = view.query || ''; $('#review-only-edited').checked = view.onlyEdited || false;
  $('#review-loading').hidden = true; $('#review-controls').hidden = false;
  render();
  if (store.status.recoveryUsed) announce('تم استرجاع المراجعة من نسخة الحفظ الاحتياطية على الجهاز.');
  const targetScroll = view.scrollY || 0;
  requestAnimationFrame(() => {window.scrollTo({top: targetScroll, behavior: 'instant'}); restoring = false;});
  $('#review-group').addEventListener('change', () => {render(); rememberView();});
  $('#review-only-edited').addEventListener('change', () => {render(); rememberView();});
  $('#review-search').addEventListener('input', () => {render(); rememberView();});
  $('#review-download').onclick = () => download('review');
  $('#review-backup').onclick = () => download('backup');
  $('#review-retry').onclick = () => {store.save(); showSavedState();};
  $('#review-restore').addEventListener('change', async event => {
    const file = event.target.files[0]; if (!file) return;
    try {
      if (file.size > 1000000) throw new Error('الملف كبير. اختر ملف النسخة الاحتياطية الذي نزّلته من هذه الصفحة.');
      const imported = validateSnapshot(JSON.parse(await file.text()), data.items);
      const count = Object.keys(imported.entries).length;
      const conflicts = Object.entries(imported.entries).filter(([id, entry]) => store.snapshot.entries[id] && store.snapshot.entries[id].title !== entry.title).length;
      if (!confirm('استعادة ' + number(count) + ' اسم من الملف ودمجه مع المسودة الحالية؟' + (conflicts ? '\nسيستبدل الملف ' + number(conflicts) + ' اسم مختلف في مسودتك.' : ''))) return;
      store.importSnapshot(imported); render(); announce('تم استيراد النسخة الاحتياطية. ' + (store.status.saved ? 'وحُفظت على هذا الجهاز.' : 'نزّل نسخة احتياطية قبل المغادرة.'));
    } catch (error) { announce(error instanceof SyntaxError ? 'الملف غير صالح. اختر ملف JSON الذي نزّلته من هذه الصفحة.' : error.message); }
    finally { event.target.value = ''; }
  });
  window.addEventListener('scroll', () => {clearTimeout(scrollTimer); scrollTimer = setTimeout(rememberView, 250);}, {passive: true});
  window.addEventListener('pagehide', rememberView);
  document.addEventListener('visibilitychange', () => {if (document.hidden) rememberView();});
  window.addEventListener('beforeunload', event => {if (!store.status.saved) {event.preventDefault(); event.returnValue = '';}});
  window.addEventListener('storage', event => {
    if (![STORAGE_KEY, RECOVERY_KEY].includes(event.key)) return;
    store.synchronize();
    if (document.activeElement?.closest('.review-card')) {showSavedState(); return;}
    render();
  });
}

$('#review-close-image').onclick = () => $('#review-image-dialog').close();
$('#review-image-dialog').addEventListener('click', event => {if (event.target === $('#review-image-dialog')) $('#review-image-dialog').close();});
start().catch(error => {$('#review-loading').textContent = error.message; $('#review-save-status').textContent = 'تعذر فتح المراجعة'; $('#review-save-status').dataset.state = 'error';});
