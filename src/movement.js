import {animate} from 'motion/mini';
import {initBrandRails} from './marquee.js';
import {initBranchMaps} from './branches.js';
initBrandRails();initBranchMaps();
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
if(!reduced.matches){
 document.querySelectorAll('[data-hero-enter]').forEach((el,i)=>animate(el,{opacity:[.8,1],transform:['translateY(16px)','translateY(0px)']},{duration:.45,delay:i*.08,ease:[.22,1,.36,1]}));
 const observer=new IntersectionObserver(entries=>{for(const entry of entries){if(!entry.isIntersecting)continue;observer.unobserve(entry.target);animate(entry.target,{opacity:[.7,1],transform:['translateY(18px)','translateY(0px)']},{duration:.4,ease:[.22,1,.36,1]})}},{threshold:.12});
 document.querySelectorAll('[data-reveal]').forEach(el=>observer.observe(el));
}
