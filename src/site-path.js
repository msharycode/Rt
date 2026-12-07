const basePath = (document.querySelector('meta[name="site-base-path"]')?.content || '').replace(/\/$/, '');

export function sitePath(path) {
  return basePath + path;
}
