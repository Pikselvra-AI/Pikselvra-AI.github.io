"use strict";
window.PikselvraLanguage = {
  initial(supported) {
    try {
      const saved = localStorage.getItem('pikselvra-website-language');
      if (supported.includes(saved)) return saved;
    } catch { /* Storage is optional. */ }
    const languages = navigator.languages?.length ? navigator.languages : [navigator.language];
    for (const language of languages) {
      const normalized = String(language).toLowerCase().replace(/_/g, '-');
      const exact = supported.find(code => code.toLowerCase() === normalized);
      if (exact) return exact;
      const base = normalized.split('-')[0];
      const match = supported.find(code => code.toLowerCase().split('-')[0] === base);
      if (match) return match;
    }
    return 'en';
  },
  save(language) {
    try { localStorage.setItem('pikselvra-website-language', language); } catch { /* Storage is optional. */ }
  },
};
