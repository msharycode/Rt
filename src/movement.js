import {initBrandRails} from './marquee.js';
import {initBranchMaps} from './branches.js';
initBrandRails();initBranchMaps();
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
if(!reduced.matches){
 const reveal=el=>el.animate([{opacity:.8,transform:'translateY(10px)'},{opacity:1,transform:'translateY(0)'}],{duration:280,easing:'ease-out'});
 document.querySelectorAll('[data-hero-enter]').forEach(reveal);
 const observer=new IntersectionObserver(entries=>{for(const entry of entries){if(!entry.isIntersecting)continue;observer.unobserve(entry.target);reveal(entry.target)}},{threshold:.12});
 document.querySelectorAll('[data-reveal]').forEach(el=>observer.observe(el));
}
