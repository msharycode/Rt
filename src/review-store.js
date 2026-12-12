export const STORAGE_KEY = 'rt-sparepart:name-review:v1';
export const RECOVERY_KEY = STORAGE_KEY + ':recovery';
export const PROJECT = 'rt-sparepart';
export const FORMAT = 'rt-catalog-name-review';

const text = value => typeof value === 'string';
const plain = value => value && typeof value === 'object' && !Array.isArray(value);
const empty = () => ({format: FORMAT, version: 1, project: PROJECT, entries: {}, view: {}, viewUpdatedAt: 0});

export function validateSnapshot(value, items) {
  if (!plain(value) || value.format !== FORMAT || value.version !== 1 || value.project !== PROJECT || !plain(value.entries)) {
    throw new Error('هذا الملف ليس نسخة مراجعة أسماء اتحاد النظم التجارية.');
  }
  const known = new Map(items.map(item => [item.id, item]));
  const result = empty();
  for (const [id, entry] of Object.entries(value.entries)) {
    if (!known.has(id) || !plain(entry) || !text(entry.title) || entry.title.length > 160 || !text(entry.originalTitle) || entry.originalTitle.length > 160 || !Number.isSafeInteger(entry.updatedAt) || entry.updatedAt < 0) {
      throw new Error('توجد بيانات غير صالحة في ملف المراجعة؛ لم يتم استيراده.');
    }
    result.entries[id] = {title: entry.title, originalTitle: entry.originalTitle, updatedAt: entry.updatedAt};
  }
  if (plain(value.view)) {
    const view = value.view;
    result.view = {
      group: text(view.group) ? view.group.slice(0, 40) : 'all',
      query: text(view.query) ? view.query.slice(0, 160) : '',
      onlyEdited: view.onlyEdited === true,
      scrollY: Number.isFinite(view.scrollY) ? Math.max(0, view.scrollY) : 0,
    };
  }
  result.viewUpdatedAt = Number.isSafeInteger(value.viewUpdatedAt) ? value.viewUpdatedAt : 0;
  return result;
}

export function mergeSnapshots(first, second) {
  const result = {...first, entries: {...first.entries}};
  for (const [id, value] of Object.entries(second.entries)) {
    if (!result.entries[id] || value.updatedAt > result.entries[id].updatedAt) result.entries[id] = value;
  }
  if (second.viewUpdatedAt > result.viewUpdatedAt) {
    result.view = second.view;
    result.viewUpdatedAt = second.viewUpdatedAt;
  }
  return result;
}

export function changedItems(snapshot, items) {
  return items.filter(item => snapshot.entries[item.id] && snapshot.entries[item.id].title.trim() !== item.title.trim());
}

export function openReviewStore(storage, items, clock = Date.now) {
  let snapshot = empty();
  let lastStamp = 0;
  let saved = false;
  let recoveryUsed = false;
  let message = '';
  const known = new Map(items.map(item => [item.id, item]));

  function read() {
    const valid = [];
    let corrupt = false;
    let found = false;
    for (const key of [STORAGE_KEY, RECOVERY_KEY]) {
      const raw = storage.getItem(key);
      if (!raw) continue;
      found = true;
      try { valid.push({key, value: validateSnapshot(JSON.parse(raw), items)}); }
      catch { corrupt = true; }
    }
    if (!valid.length && found) throw new Error('تعذر قراءة المسودة المحفوظة. استعد نسخة احتياطية قبل المتابعة.');
    recoveryUsed = corrupt && valid.some(row => row.key === RECOVERY_KEY);
    return valid.reduce((value, row) => mergeSnapshots(value, row.value), empty());
  }

  try { snapshot = read(); saved = true; }
  catch (error) { message = error.message || 'التخزين غير متاح في هذا المتصفح.'; }

  function stamp() {
    lastStamp = Math.max(clock(), lastStamp + 1, snapshot.viewUpdatedAt + 1, ...Object.values(snapshot.entries).map(entry => entry.updatedAt + 1));
    return lastStamp;
  }

  function save(replaceUnreadable = false) {
    try {
      // Merge before writing so another open tab's edits are retained.
      try { snapshot = mergeSnapshots(snapshot, read()); }
      catch (error) { if (!replaceUnreadable) throw error; }
      const raw = JSON.stringify(snapshot);
      storage.setItem(STORAGE_KEY, raw);
      if (storage.getItem(STORAGE_KEY) !== raw) throw new Error('تعذر التحقق من حفظ التعديلات.');
      saved = true;
      message = '';
      try { storage.setItem(RECOVERY_KEY, raw); }
      catch { message = 'حُفظت المسودة، لكن تعذر إنشاء نسخة الاسترجاع. نزّل نسخة احتياطية.'; }
      return true;
    } catch (error) {
      saved = false;
      message = 'لم تُحفظ آخر التعديلات على الجهاز. نزّل نسخة احتياطية قبل الخروج.';
      return false;
    }
  }

  return {
    get snapshot() { return snapshot; },
    get status() { return {saved, recoveryUsed, message}; },
    save,
    setTitle(id, title) {
      const item = known.get(id);
      if (!item || !text(title) || title.length > 160) throw new Error('اسم غير صالح.');
      const previous = snapshot.entries[id];
      // An earlier draft may already be the published name after an import.
      // Start subsequent corrections from that current published baseline.
      const originalTitle = previous && previous.title.trim() !== item.title.trim() ? previous.originalTitle : item.title;
      snapshot.entries[id] = {title, originalTitle, updatedAt: stamp()};
      return save();
    },
    setView(view) {
      snapshot.view = {...snapshot.view, ...view};
      snapshot.viewUpdatedAt = stamp();
      return save();
    },
    synchronize() {
      try { snapshot = mergeSnapshots(snapshot, read()); }
      catch { /* The local draft stays available for export. */ }
    },
    importSnapshot(value) {
      const imported = validateSnapshot(value, items);
      // Validate the entire file before changing any current draft.
      const entries = {};
      for (const [id, entry] of Object.entries(imported.entries)) entries[id] = {...entry, updatedAt: stamp()};
      snapshot.entries = {...snapshot.entries, ...entries};
      return save(true);
    },
    exportSnapshot(purpose = 'backup') {
      return {...snapshot, purpose, exportedAt: new Date(clock()).toISOString(), changes: changedItems(snapshot, items).map(item => ({id: item.id, image: item.src, group: item.group, originalTitle: snapshot.entries[item.id].originalTitle, title: snapshot.entries[item.id].title.trim()}))};
    },
  };
}
