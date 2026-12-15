const basePath = (document.querySelector('meta[name="site-base-path"]')?.content || '').replace(/\/$/, '');

export function sitePath(path) {
  const english=document.documentElement.lang==='en';
  const localized=english&&(path==='/'||path.startsWith('/products/')||path==='/catalog-data.json');
  return basePath + (localized?'/en':'') + path;
}
