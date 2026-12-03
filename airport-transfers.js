(() => {
  'use strict';
  const container = document.querySelector('[data-airport-transfers]');
  if (!container) return;
  const lang = document.documentElement.lang;
  const locale = {pt:'pt-BR',en:'en-US',es:'es-ES'}[lang] || 'pt-BR';
  const words = {
    pt:{consult:'Consulte o tempo atual no Google Maps.',car:'de carro',updated:'Última consulta:',refresh:'Última consulta com data e hora. Atualiza a cada 30 min ou ao voltar do trajeto. Sujeito ao trânsito.',failed:'Não foi possível atualizar agora. Mantida a última consulta.'},
    en:{consult:'Check the current travel time on Google Maps.',car:'by car',updated:'Last checked:',refresh:'Last check with date and time. Updates every 30 min or on return from directions. Traffic may vary.',failed:'Unable to update now. The last check is still shown.'},
    es:{consult:'Consulta el tiempo actual en Google Maps.',car:'en coche',updated:'Última consulta:',refresh:'Última consulta con fecha y hora. Se actualiza cada 30 min o al volver del trayecto. Sujeto al tráfico.',failed:'No se pudo actualizar ahora. Se mantiene la última consulta.'}
  }[lang] || {};
  const status = container.querySelector('[data-transfer-status]');
  const note = container.querySelector('[data-transfer-note]');
  const refreshButton=document.createElement('button');
  refreshButton.type='button';refreshButton.className='airport-refresh';
  refreshButton.textContent={pt:'Consultar tempo do percurso',en:'Check travel time',es:'Consultar tiempo del trayecto'}[lang] || 'Check travel time';
  note.after(refreshButton);
  refreshButton.addEventListener('click',()=>{refreshOnReturn=true;refresh();});
  const storageKey = 'posto6-airport-estimates-v1';
  const returnKey = 'posto6-airport-route-return';
  let refreshOnReturn = performance.getEntriesByType('navigation')[0]?.type==='reload';
  try {refreshOnReturn = refreshOnReturn || sessionStorage.getItem(returnKey)==='1';} catch {}
  container.addEventListener('click',event=>{
    if (!event.target.closest('.airport-transfer a')) return;
    refreshOnReturn = true;
    try {sessionStorage.setItem(returnKey,'1');} catch {}
  },true);
  const estimates = new Map();
  let expiresAt = 0, pending = false;
  function valid(route) {
    return ['sdu','gig'].includes(route?.id) && Number.isFinite(route.minutes) && route.minutes>0 &&
      Number.isFinite(route.distanceMeters) && route.distanceMeters>0 &&
      Number.isFinite(Date.parse(route.updatedAt)) && Date.parse(route.updatedAt)<=Date.now()+60000;
  }
  function render(failed = false) {
    for (const output of container.querySelectorAll('[data-transfer-time]')) {
      const route = estimates.get(output.dataset.transferTime);
      const minutes = route ? Math.ceil(route.minutes) : 0;
      const duration = `${String(Math.floor(minutes/60)).padStart(2,'0')}:${String(minutes%60).padStart(2,'0')}`;
      output.textContent = route ? `≈ ${duration}` : '';
      output.title = route ? `${words.car} · ${new Intl.NumberFormat(locale,{maximumFractionDigits:1}).format(route.distanceMeters/1000)} km` : '';
      const caption = container.querySelector(`[data-transfer-checked="${output.dataset.transferTime}"]`);
      if (caption) {
        caption.hidden = !route;
        caption.textContent = route ? `${words.updated} ${new Intl.DateTimeFormat(locale,{timeZone:'America/Sao_Paulo',day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).format(new Date(route.updatedAt))} (Brasília).` : '';
      }
    }
    status.textContent = estimates.size ? (failed ? words.failed : '') : words.consult;
    note.textContent = estimates.size ? words.refresh : '';
  }
  try {
    const saved = JSON.parse(localStorage.getItem(storageKey));
    for (const route of saved?.routes || []) if (valid(route)) estimates.set(route.id,route);
  } catch { /* Storage can be unavailable in private browsing. */ }
  render();
  async function refresh() {
    if (pending) return;
    pending = true;
    refreshButton.disabled=true;
    const force = refreshOnReturn;
    refreshOnReturn = false;
    if (force) {try {sessionStorage.removeItem(returnKey);} catch {}}
    try {
      const response = await fetch('/api/airport-transfers'+(force?'?refresh=1&requestedAt='+Date.now():''),{cache:'no-store',signal:AbortSignal.timeout(15000)});
      if (!response.ok) throw new Error('Unavailable');
      const data = await response.json();
      const expiry = Date.parse(data.expiresAt);
      if (!data.available || !Number.isFinite(expiry) || expiry<=Date.now()) throw new Error('Unavailable');
      let updated = 0;
      for (const route of data.routes || []) {
        const candidate = {...route,updatedAt:data.updatedAt};
        if (!route.available || !valid(candidate)) continue;
        const previous = estimates.get(route.id);
        if (!previous || Date.parse(candidate.updatedAt)>=Date.parse(previous.updatedAt)) estimates.set(route.id,candidate);
        updated++;
      }
      if (!updated) throw new Error('Unavailable');
      expiresAt = expiry;
      try {localStorage.setItem(storageKey,JSON.stringify({routes:[...estimates.values()]}));} catch { /* Keep in-memory values when storage is unavailable. */ }
      render(updated<2);
    } catch {
      // Retain the real last result and its original consultation timestamp.
      render(true);
    } finally {
      pending=false;
      refreshButton.disabled=false;
      if (refreshOnReturn && !document.hidden) refresh();
    }
  }
  refresh();
  window.addEventListener('pageshow',event=>{if(event.persisted)refresh();});
  window.addEventListener('focus',()=>{if(refreshOnReturn && !document.hidden)refresh();});
  setInterval(()=>{if(!document.hidden)refresh();},30*60*1000);
  document.addEventListener('visibilitychange',()=>{if(!document.hidden && (refreshOnReturn || expiresAt<=Date.now()))refresh();});
})();
