"use strict";
const sections = document.querySelectorAll('[data-document-language]');
const languageSelect = document.querySelector('.language-select');
function setLanguage(language) {
  document.documentElement.lang = language;
  languageSelect.value = language;
  languageSelect.setAttribute('aria-label', language === 'ru' ? 'Язык' : 'Language');
  sections.forEach(section => {
    section.hidden = section.dataset.documentLanguage !== language;
    if (!section.hidden) document.title = `${section.querySelector('h1').textContent} — Pikselvra AI`;
  });
}
setLanguage(window.PikselvraLanguage.initial(Array.from(languageSelect.options, option => option.value)));
languageSelect.addEventListener('change', () => {
  setLanguage(languageSelect.value);
  window.PikselvraLanguage.save(languageSelect.value);
});
