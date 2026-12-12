import assert from 'node:assert/strict';
import {openReviewStore, STORAGE_KEY, RECOVERY_KEY, changedItems} from '../src/review-store.js';

const items = [
  {id: 'p08-x310', title: 'مضخة هيدروليك', src: '/assets/parts/p08-x310.webp', group: 'مضخات'},
  {id: 'p08-x311', title: 'مضخة أخرى', src: '/assets/parts/p08-x311.webp', group: 'مضخات'},
];
const values = new Map();
let blocked = false;
const storage = {getItem: key => values.get(key) ?? null, setItem(key, value) {if (blocked) throw new Error('Quota exceeded'); values.set(key, value);}};
let time = 1800000000000;
const clock = () => ++time;

const first = openReviewStore(storage, items, clock);
assert.equal(first.setTitle(items[0].id, 'طرمبة رفع'), true);
assert.equal(first.setView({group: 'g01', query: 'رفع', onlyEdited: true, scrollY: 843}), true);
const reopened = openReviewStore(storage, items, clock);
assert.equal(reopened.snapshot.entries[items[0].id].title, 'طرمبة رفع', 'The last keystroke survives closing and reopening');
assert.equal(reopened.snapshot.view.scrollY, 843);
assert.equal(reopened.snapshot.view.query, 'رفع');
assert.equal(reopened.snapshot.view.onlyEdited, true);
assert.equal(reopened.status.saved, true);

// Reopening through the recovery copy must not silently drop the draft.
const good = values.get(STORAGE_KEY);
values.set(STORAGE_KEY, '{broken');
const recovered = openReviewStore(storage, items, clock);
assert.equal(recovered.status.recoveryUsed, true);
assert.equal(recovered.snapshot.entries[items[0].id].title, 'طرمبة رفع');
assert.equal(recovered.save(), true);
assert.doesNotThrow(() => JSON.parse(values.get(STORAGE_KEY)));

// Storage failure retains the unsaved text and makes the failure visible.
blocked = true;
assert.equal(recovered.setTitle(items[0].id, 'اسم جديد غير محفوظ'), false);
assert.equal(recovered.status.saved, false);
assert.match(recovered.status.message, /لم تُحفظ/);
const backup = recovered.exportSnapshot();
assert.equal(backup.entries[items[0].id].title, 'اسم جديد غير محفوظ');
assert.equal(JSON.parse(values.get(STORAGE_KEY)).entries[items[0].id].title, 'طرمبة رفع');
blocked = false;
assert.equal(recovered.save(), true);
assert.equal(openReviewStore(storage, items, clock).snapshot.entries[items[0].id].title, 'اسم جديد غير محفوظ');

// Two open tabs editing different items must not overwrite each other.
const tabA = openReviewStore(storage, items, clock);
const tabB = openReviewStore(storage, items, clock);
tabA.setTitle(items[0].id, 'اسم النافذة الأولى');
tabB.setTitle(items[1].id, 'اسم النافذة الثانية');
const merged = openReviewStore(storage, items, clock);
assert.equal(merged.snapshot.entries[items[0].id].title, 'اسم النافذة الأولى');
assert.equal(merged.snapshot.entries[items[1].id].title, 'اسم النافذة الثانية');

// Restore onto another device, including deliberate unfinished empty fields.
const otherValues = new Map();
const otherStorage = {getItem: key => otherValues.get(key) ?? null, setItem: (key, value) => otherValues.set(key, value)};
const other = openReviewStore(otherStorage, items, clock);
assert.equal(other.importSnapshot(backup), true);
assert.equal(openReviewStore(otherStorage, items, clock).snapshot.entries[items[0].id].title, 'اسم جديد غير محفوظ');
other.setTitle(items[0].id, '');
assert.equal(openReviewStore(otherStorage, items, clock).snapshot.entries[items[0].id].title, '');
assert.equal(other.exportSnapshot('review').changes[0].title, '');
other.setTitle(items[0].id, items[0].title);
assert.equal(changedItems(other.snapshot, items).length, 0);

// A bad or foreign file must leave the current draft completely intact.
const previous = JSON.stringify(other.snapshot);
assert.throws(() => other.importSnapshot({...backup, project: 'another-company'}));
assert.throws(() => other.importSnapshot({...backup, entries: {...backup.entries, unknown: {title: 'x', originalTitle: 'y', updatedAt: 1}}}));
assert.equal(JSON.stringify(other.snapshot), previous);

// Explicit import repairs a browser whose two stored copies are unreadable.
values.set(STORAGE_KEY, '{broken'); values.set(RECOVERY_KEY, '{broken');
const damaged = openReviewStore(storage, items, clock);
assert.equal(damaged.status.saved, false);
assert.equal(damaged.importSnapshot(JSON.parse(good)), true);
assert.equal(openReviewStore(storage, items, clock).snapshot.entries[items[0].id].title, 'طرمبة رفع');

// After accepted names are published, the next edit must use the new baseline.
const acceptedItems = items.map((item, index) => index === 0 ? {...item, title: 'طرمبة رفع'} : item);
const accepted = openReviewStore(storage, acceptedItems, clock);
assert.equal(changedItems(accepted.snapshot, acceptedItems).length, 0);
accepted.setTitle(items[0].id, 'طرمبة رفع جديدة');
assert.equal(accepted.exportSnapshot('review').changes[0].originalTitle, 'طرمبة رفع');
assert.equal(accepted.exportSnapshot('review').changes[0].title, 'طرمبة رفع جديدة');

console.log('Passed: immediate persistence, reopen, position restore, recovery copy, quota failure, retry, multi-tab merge, backup import, unfinished drafts, invalid-file rejection and damaged-storage repair.');
