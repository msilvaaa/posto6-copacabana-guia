(() => {
  'use strict';
  const container = document.querySelector('[data-airport-transfers]');
  if (!container) return;
  const lang = document.documentElement.lang;
  const locale = {pt:'pt-BR',en:'en-US',es:'es-ES'}[lang] || 'pt-BR';
  const words = {
    pt:{consult:'Não foi possível consultar agora. Tente novamente.',car:'de carro',updated:'Última consulta:',failed:'Não foi possível atualizar agora. Mantida a última consulta.'},
    en:{consult:'Unable to check now. Please try again.',car:'by car',updated:'Last checked:',failed:'Unable to update now. The last check is still shown.'},
    es:{consult:'No se pudo consultar ahora. Inténtalo de nuevo.',car:'en coche',updated:'Última consulta:',failed:'No se pudo actualizar ahora. Se mantiene la última consulta.'}
  }[lang] || {};
  const status = container.querySelector('[data-transfer-status]');
  const note = container.querySelector('[data-transfer-note]');
  const refreshButton=document.createElement('button');
  refreshButton.type='button';refreshButton.className='airport-refresh';
  refreshButton.textContent={pt:'Tempo percurso',en:'Travel time',es:'Tiempo de viaje'}[lang] || 'Travel time';
  note.after(refreshButton);
  refreshButton.addEventListener('click',refresh);
  const storageKey = 'posto6-airport-estimates-v1';
  const estimates = new Map();
  let pending = false;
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
    status.textContent = failed ? (estimates.size ? words.failed : words.consult) : '';
    note.textContent = '';
    note.hidden = true;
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
    try {
      const response = await fetch('/api/airport-transfers?refresh=1&requestedAt='+Date.now(),{cache:'no-store',signal:AbortSignal.timeout(15000)});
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
      try {localStorage.setItem(storageKey,JSON.stringify({routes:[...estimates.values()]}));} catch { /* Keep in-memory values when storage is unavailable. */ }
      render(updated<2);
    } catch {
      // Retain the real last result and its original consultation timestamp.
      render(true);
    } finally {
      pending=false;
      refreshButton.disabled=false;
    }
  }
})();
