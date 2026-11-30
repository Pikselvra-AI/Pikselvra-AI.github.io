"use strict";
const sections = document.querySelectorAll('[data-document-language]');
const buttons = document.querySelectorAll('[data-language]');
function setLanguage(language) {
  document.documentElement.lang = language;
  sections.forEach(section => {
    section.hidden = section.dataset.documentLanguage !== language;
    if (!section.hidden) document.title = `${section.querySelector('h1').textContent} — Pikselvra AI`;
  });
  buttons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.language === language)));
}
let language = navigator.language.toLowerCase().startsWith('ru') ? 'ru' : 'en';
try {
  const saved = localStorage.getItem('pikselvra-website-language');
  if (saved === 'ru' || saved === 'en') language = saved;
} catch { /* Storage is optional. */ }
setLanguage(language);
buttons.forEach(button => button.addEventListener('click', () => {
  setLanguage(button.dataset.language);
  try { localStorage.setItem('pikselvra-website-language', button.dataset.language); } catch { /* Storage is optional. */ }
}));
