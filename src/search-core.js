import Fuse from 'fuse.js';
export const normalize=s=>String(s||'').toLowerCase().replace(/[أإآٱ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').replace(/[ًٌٍَُِّْـ]/g,'').replace(/[٠-٩]/g,c=>'٠١٢٣٤٥٦٧٨٩'.indexOf(c)).replace(/[^\p{L}\p{N}\s]/gu,' ').replace(/\s+/g,' ').trim();
export function createSearch(items){
 const rows=items.map(item=>({...item,_search:normalize((item.specific?[item.title,item.description,item.searchAliases,item.aliases,item.ref,item.id]:[item.title,item.description,item.searchAliases,item.group,item.english,item.aliases,item.ref,item.id]).join(' '))}));
 const fuse=new Fuse(rows,{keys:['_search'],includeScore:true,threshold:.3,ignoreLocation:true,minMatchCharLength:2,ignoreFieldNorm:true});
 return function find(query){const q=normalize(query);if(!q)return rows;const terms=q.split(' ').filter(t=>!['قطعه','قطع','ابحث','عن','part','parts','search','for'].includes(t));if(!terms.length)return rows;
  const direct=rows.filter(r=>terms.every(t=>r._search.includes(t)));if(direct.length)return direct;
  const matches=terms.map(t=>new Set(fuse.search(t).map(m=>m.item.id)));return rows.filter(r=>matches.every(set=>set.has(r.id)));
 };
}
