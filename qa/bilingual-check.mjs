import assert from 'node:assert/strict';
import fs from 'node:fs';
import {createSearch} from '../src/search-core.js';
const ar=JSON.parse(fs.readFileSync('dist/catalog-data.json'));
const en=JSON.parse(fs.readFileSync('dist/en/catalog-data.json'));
assert.equal(ar.items.length,219);assert.equal(en.items.length,219);
for(const [data,other] of [[ar,en],[en,ar]]){
 const find=createSearch(data.items);
 for(const query of ['فلتر هواء','air filter','مساعدات غمارة','cab shock absorber','خزان ديزل','diesel tank','RT-P22-X1128']){
  assert.deepEqual(find(query).map(x=>x.id),createSearch(other.items)(query).map(x=>x.id),query);
 }
 for(const item of data.items){
  const original=ar.items.find(x=>x.id===item.id);
  assert.equal(item.src,original.src);assert.equal(item.ref,original.ref);
  assert.equal(new URL(item.contact).searchParams.get('phone'),'966567365718');
 }
}
for(const item of en.items){
 assert.ok(!/[\u0600-\u06ff]/u.test(item.title+' '+item.description));
 assert.ok(!/[\u0600-\u06ff]/u.test(new URL(item.contact).searchParams.get('text')));
 assert.ok(item.href.startsWith('/en/products/'));
}
const queries=['air filter','brake pads','hydraulic pump','diesel tank','wheel chocks'];
const timings=[];
const find=createSearch(en.items);
for(const query of queries){let start=performance.now();const result=find(query);assert.ok(result.length);timings.push({query,results:result.length,ms:Math.round((performance.now()-start)*100)/100})}
console.log(JSON.stringify({status:'passed',languages:2,imagesPerLanguage:219,queries:timings}));
