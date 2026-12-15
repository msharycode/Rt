export const isEnglish = document.documentElement.lang === 'en';
export const locale = isEnglish ? 'en' : 'ar';
export const t = (arabic, english) => isEnglish ? english : arabic;
