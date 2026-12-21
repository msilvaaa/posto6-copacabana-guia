(() => {
  'use strict';
  const root = document.documentElement;
  const key = 'posto6-theme';
  const words = {
    pt: {dark:'Ativar modo escuro', light:'Ativar modo claro'},
    en: {dark:'Switch to dark mode', light:'Switch to light mode'},
    es: {dark:'Activar modo oscuro', light:'Activar modo claro'}
  }[root.lang] || {dark:'Ativar modo escuro', light:'Ativar modo claro'};
  // Keep a manual choice only when following links within the guide.
  const navigation = window.performance?.getEntriesByType?.('navigation')[0];
  const internal = document.referrer?.startsWith(window.location.origin + '/');
  if (navigation?.type === 'reload' || (!internal && navigation?.type !== 'back_forward')) {
    try {sessionStorage.removeItem(key);} catch { /* Storage may be disabled. */ }
  }
  function stored() {
    try {return sessionStorage.getItem(key);}
    catch {return null;}
  }
  function apply(mode) {
    root.dataset.theme = mode === 'dark' ? 'dark' : 'light';
    const dark = root.dataset.theme === 'dark';
    for (const button of document.querySelectorAll('[data-theme-toggle]')) {
      button.setAttribute('aria-pressed', String(dark));
      button.setAttribute('aria-label', dark ? words.light : words.dark);
      button.title = dark ? words.light : words.dark;
      const symbol = button.querySelector('[data-theme-symbol]');
      if (symbol) symbol.textContent = dark ? '☀' : '☾';
    }
  }
  apply(stored());
  function setup() {
    apply(root.dataset.theme);
    for (const button of document.querySelectorAll('[data-theme-toggle]')) {
      button.addEventListener('click', () => {
        const mode = root.dataset.theme === 'dark' ? 'light' : 'dark';
        try {sessionStorage.setItem(key, mode);} catch { /* The button also works without persistent storage. */ }
        apply(mode);
      });
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', setup, {once:true});
  else setup();
  window.addEventListener('pageshow', event => {
    if (event.persisted) {
      apply(stored());
    }
  });
})();
