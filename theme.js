(() => {
  'use strict';
  const root = document.documentElement;
  const key = 'posto6-theme';
  const words = {
    pt: {dark:'Ativar modo escuro', light:'Ativar modo claro'},
    en: {dark:'Switch to dark mode', light:'Switch to light mode'},
    es: {dark:'Activar modo oscuro', light:'Activar modo claro'}
  }[root.lang] || {dark:'Ativar modo escuro', light:'Ativar modo claro'};
  const system = window.matchMedia?.('(prefers-color-scheme: dark)');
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
  let choice = stored();
  function sync() {
    apply(choice || (system?.matches ? 'dark' : 'light'));
  }
  sync();
  if (system?.addEventListener) system.addEventListener('change', sync);
  else system?.addListener?.(sync);
  function setup() {
    apply(root.dataset.theme);
    for (const button of document.querySelectorAll('[data-theme-toggle]')) {
      button.addEventListener('click', () => {
        const mode = root.dataset.theme === 'dark' ? 'light' : 'dark';
        choice = mode;
        try {sessionStorage.setItem(key, mode);} catch { /* The button also works without persistent storage. */ }
        apply(mode);
      });
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', setup, {once:true});
  else setup();
  window.addEventListener('pageshow', event => {
    if (event.persisted) {
      choice = stored();
      sync();
    }
  });
})();
