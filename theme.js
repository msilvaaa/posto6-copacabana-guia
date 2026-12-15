(() => {
  'use strict';
  const root = document.documentElement;
  const key = 'posto6-theme';
  const words = {
    pt: {dark:'Ativar modo escuro', light:'Ativar modo claro'},
    en: {dark:'Switch to dark mode', light:'Switch to light mode'},
    es: {dark:'Activar modo oscuro', light:'Activar modo claro'}
  }[root.lang] || {dark:'Ativar modo escuro', light:'Ativar modo claro'};
  const system = typeof window.matchMedia === 'function'
    ? window.matchMedia('(prefers-color-scheme: dark)') : null;
  function stored() {
    try {
      const value = localStorage.getItem(key);
      return value === 'dark' || value === 'light' ? value : null;
    } catch {return null;}
  }
  let choice = stored();
  function preferred() {return choice || (system && system.matches ? 'dark' : 'light');}
  function sync() {choice = stored(); apply(preferred());}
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
  apply(preferred());
  function setup() {
    apply(root.dataset.theme);
    for (const button of document.querySelectorAll('[data-theme-toggle]')) {
      button.addEventListener('click', () => {
        const mode = root.dataset.theme === 'dark' ? 'light' : 'dark';
        choice = mode;
        try {localStorage.setItem(key, mode);} catch { /* The button also works without persistent storage. */ }
        apply(mode);
      });
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', setup, {once:true});
  else setup();
  function systemChanged() {if (!choice) apply(preferred());}
  if (system) {
    if (typeof system.addEventListener === 'function') system.addEventListener('change', systemChanged);
    else if (typeof system.addListener === 'function') system.addListener(systemChanged);
  }
  window.addEventListener('storage', event => {if (event.key === key || event.key === null) sync();});
  window.addEventListener('pageshow', event => {if (event.persisted) sync();});
})();
