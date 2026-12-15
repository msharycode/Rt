import {t} from './i18n.js';
export function initBranchMaps(){
 for(const section of document.querySelectorAll('[data-branch-section]')){
  function select(city){
   for(const button of section.querySelectorAll('[data-map-city],[data-branch-city]')){const active=(button.dataset.mapCity||button.dataset.branchCity)===city;button.classList.toggle('is-selected',active);button.setAttribute('aria-pressed',String(active))}
   section.querySelector('[data-selected-city]').textContent=city;
   section.querySelector('[data-selected-branch-contact]').href='https://api.whatsapp.com/send?'+new URLSearchParams({phone:'966567365718',text:t('السلام عليكم ورحمة الله وبركاته\nاستفسار عن فرع ','Hello,\nI would like to ask about the branch in ')+city});
   const field=document.querySelector('#request-city');if(field){field.value=city;field.dispatchEvent(new Event('change',{bubbles:true}))}
  }
  section.addEventListener('click',e=>{const button=e.target.closest('[data-map-city],[data-branch-city]');if(button)select(button.dataset.mapCity||button.dataset.branchCity)});
 }
}
