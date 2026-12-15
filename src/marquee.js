export function initBrandRails(){
 for(const rail of document.querySelectorAll('.brand-marquee')){
  const track=rail.querySelector('.brand-track'),sequence=track?.querySelector('.brand-sequence');if(!sequence)continue;
  let width=0;
  function size(){
   const next=sequence.getBoundingClientRect().width;if(!next)return;
   if(width===next&&track.children.length>=Math.ceil(rail.clientWidth/next)+2)return;
   width=next;for(const clone of [...track.children].slice(1))clone.remove();
   for(let i=1;i<Math.max(3,Math.ceil(rail.clientWidth/width)+2);i++){const clone=sequence.cloneNode(true);clone.setAttribute('aria-hidden','true');track.append(clone)}
   track.style.setProperty('--brand-period',`${width}px`);track.style.setProperty('--brand-duration',`${width/38}s`);rail.dataset.marqueeReady='true';
  }
  Promise.all([...sequence.querySelectorAll('img')].map(img=>img.decode().catch(()=>{}))).then(()=>{new ResizeObserver(size).observe(rail);size()});
  let visible=false;
  const pause=()=>{track.style.animationPlayState=visible&&!document.hidden?'running':'paused'};
  pause();new IntersectionObserver(entries=>{visible=entries[0].isIntersecting;pause()}).observe(rail);
  document.addEventListener('visibilitychange',pause);
 }
}
