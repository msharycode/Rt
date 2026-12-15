(() => {
  const base=(document.querySelector('meta[name="site-base-path"]')?.content||'').replace(/\/$/,'');
  function update(){
    for(const link of document.querySelectorAll('[data-language-switch]')){
      const path=location.pathname.slice(base.length)||'/';
      const other=document.documentElement.lang==='en' ? path.replace(/^\/en(?=\/)/,'') : '/en'+path;
      link.href=base+other+location.search+location.hash;
    }
  }
  update();
  addEventListener('site-navigation',update);
  addEventListener('popstate',update);
  addEventListener('hashchange',update);
})();
