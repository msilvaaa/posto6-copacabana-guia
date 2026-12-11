(() => {
 'use strict';
 const lang = document.documentElement.lang || 'pt';
 const locale = {pt:'pt-BR',en:'en-US',es:'es-ES'}[lang] || 'pt-BR';
 const strings = {
  pt:{external:'Abre em outra aba',unavailable:'Previsão indisponível no momento',rain:'Chance de chuva',updated:'Dados da previsão atualizados em',refresh:'Consulta automática a cada 3 horas. Também consultada ao abrir a página. O horário acima muda quando a previsão muda.',region:'Previsão regional para Copacabana, Rio de Janeiro.',stale:'Esta é a última previsão disponível; os dados podem estar desatualizados.'},
  en:{external:'Opens in a new tab',unavailable:'Forecast currently unavailable',rain:'Chance of rain',updated:'Forecast data updated on',refresh:'Automatically checked every 3 hours. Also checked when opening the page. The time above changes when the forecast changes.',region:'Regional forecast for Copacabana, Rio de Janeiro.',stale:'This is the last available forecast; the data may be outdated.'},
  es:{external:'Abre en otra pestaña',unavailable:'Pronóstico no disponible por el momento',rain:'Probabilidad de lluvia',updated:'Datos del pronóstico actualizados el',refresh:'Consulta automática cada 3 horas. También se consulta al abrir la página. La hora anterior cambia cuando cambia el pronóstico.',region:'Pronóstico regional para Copacabana, Río de Janeiro.',stale:'Este es el último pronóstico disponible; los datos pueden estar desactualizados.'}
 }[lang] || {};
 // Keep the guide open while external destinations open in another tab.
 function configureExternalLink(anchor) {
  const url = new URL(anchor.href, location.href);
  if (!/^https?:$/.test(url.protocol) || url.origin === location.origin) return;
  // Use the direct reservation destination on every device, skipping the short link.
  if (anchor.dataset.reservationUrl) anchor.href = anchor.dataset.reservationUrl;
  anchor.target = '_blank';
  anchor.rel = 'noopener noreferrer';
  const label = strings.external || 'Opens in a new tab';
  const originalTitle = anchor.dataset.externalOriginalTitle ?? anchor.title;
  anchor.dataset.externalOriginalTitle = originalTitle;
  const baseTitle = originalTitle.replace(/(?:\s*-\s*)?(?:Abre em outra aba|Opens in a new tab|Abre en otra pestaña|Abre nesta aba|Opens in this tab|Abre en esta pestaña)$/, '').trim();
  anchor.title = baseTitle ? `${baseTitle} - ${label}` : label;
 }
 for (const anchor of document.querySelectorAll('a[href]')) configureExternalLink(anchor);
 // Also cover links populated later, such as live football match links.
 document.addEventListener('click', event => {
  const anchor = event.target.closest?.('a[href]');
  if (anchor) configureExternalLink(anchor);
 }, true);
 // Grow invisible link targets without changing the artwork or crossing another destination.
 const guideCanvases = document.querySelectorAll('.guide-canvas');
 function expandGuideLinks(canvas) {
  const links = [...canvas.querySelectorAll('.guide-link,.guide-americanas')].filter(a => /^(https?:|tel:|mailto:)/.test(a.href));
  if (!links.length) return;
  const bounds = canvas.getBoundingClientRect();
  const rect = e => { const r=e.getBoundingClientRect(); return {left:r.left,top:r.top,right:r.right,bottom:r.bottom,width:r.width,height:r.height}; };
  const originals = links.map(rect);
  const desired = originals.map(r => {
   const x=Math.max(12,(44-r.width)/2), y=Math.max(8,(44-r.height)/2);
   return {left:Math.max(bounds.left,r.left-x),right:Math.min(bounds.right,r.right+x),top:Math.max(bounds.top,r.top-y),bottom:Math.min(bounds.bottom,r.bottom+y)};
  });
  const controls = [...document.querySelectorAll('.site-step,.site-round,.site-whatsapp')].map(e => ({rect:rect(e),desired:rect(e)}));
  const intersects = (a,b) => a.left<b.right && a.right>b.left && a.top<b.bottom && a.bottom>b.top;
  links.forEach((link,index) => {
   const original=originals[index], target={...desired[index]};
   const obstacles=links.flatMap((other,j) => j===index || other.href===link.href ? [] : [{rect:originals[j],desired:desired[j]}]).concat(controls);
   for (const obstacle of obstacles) {
    if (!intersects(target,obstacle.desired)) continue;
    const other=obstacle.rect;
    if (intersects(original,other)) {
     target.left=original.left; target.right=original.right; target.top=original.top; target.bottom=original.bottom;
     continue;
    }
    const xGap=Math.max(other.left-original.right,original.left-other.right);
    const yGap=Math.max(other.top-original.bottom,original.top-other.bottom);
    if (xGap>=0 && xGap>=yGap) {
     if (original.right<=other.left) target.right=Math.min(target.right,(original.right+other.left)/2);
     else target.left=Math.max(target.left,(original.left+other.right)/2);
    } else if (yGap>=0) {
     if (original.bottom<=other.top) target.bottom=Math.min(target.bottom,(original.bottom+other.top)/2);
     else target.top=Math.max(target.top,(original.top+other.bottom)/2);
    }
   }
   for (const [side,value] of Object.entries({left:original.left-target.left,right:target.right-original.right,top:original.top-target.top,bottom:target.bottom-original.bottom})) {
    link.style.setProperty(`--hit-${side}`,`${Math.max(0,value).toFixed(2)}px`);
   }
   link.dataset.expandedHit='true';
  });
 }
 for (const canvas of guideCanvases) {
  let scheduled;
  const update=()=>{ cancelAnimationFrame(scheduled); scheduled=requestAnimationFrame(()=>expandGuideLinks(canvas)); };
  new ResizeObserver(update).observe(canvas);
  window.addEventListener('resize',update);
  update();
 }
 const viewer = document.querySelector('[data-photo-dialog]');
 const stage = document.querySelector('[data-photo-stage]');
 let trigger = null;
 document.addEventListener('click', event => {
  const source = event.target.closest('[data-photo-open]');
  if (!source || !viewer || !viewer.showModal) return;
  event.preventDefault(); trigger = source;
  stage.classList.toggle('has-guide', source.hasAttribute('data-photo-guide'));
  const canvas = source.hasAttribute('data-photo-guide') ? source.closest('.site-frame').querySelector('.guide-canvas').cloneNode(true) : null;
  const image = new Image();
  image.alt = source.dataset.photoAlt || source.querySelector('img')?.alt || '';
  image.src = source.dataset.photoSrc || source.href;
  if (canvas) {
   canvas.style.maxWidth = '';
   canvas.style.setProperty('--source-width', canvas.querySelector('.guide-image').getAttribute('width')+'px');
   stage.replaceChildren(canvas);
  } else stage.replaceChildren(image);
  stage.classList.remove('is-native');
  const button = viewer.querySelector('[data-photo-native]'); button.textContent = button.dataset.nativeLabel;
  viewer.showModal();
 });
 document.querySelector('[data-photo-close]')?.addEventListener('click', () => viewer.close());
 document.querySelector('[data-photo-native]')?.addEventListener('click', event => {
  const native = stage.classList.toggle('is-native');
  event.currentTarget.textContent = native ? event.currentTarget.dataset.fitLabel : event.currentTarget.dataset.nativeLabel;
 });
 viewer?.addEventListener('close', () => { stage.replaceChildren(); trigger?.focus(); });
 const weatherDialog = document.querySelector('[data-weather-dialog]');
 let weatherRequest;
 let weatherReadAt = 0;
 const weatherRefreshMs = 3 * 60 * 60 * 1000;
 const weatherSymbol = day => day.rain_probability>=50 ? 'rain' : String(day.code)==='113' ? 'sun' : 'cloud';
 async function loadWeather(force = false) {
  if (!force && weatherRequest && Date.now() - weatherReadAt < weatherRefreshMs) return weatherRequest;
  weatherReadAt = Date.now();
  weatherRequest = fetch('/api/weather' + (force ? '?refresh=1' : ''), {cache:'no-store', signal:AbortSignal.timeout(15000)}).then(response => {
   if (!response.ok) throw new Error('Forecast unavailable'); return response.json();
  }).catch(async () => {
   const response = await fetch('/data/weather.json', {cache:'no-cache'});
   if (!response.ok) throw new Error('Forecast unavailable');
   const saved = await response.json();
   return {...saved, liveCheckFailed:true};
  }).then(data => {
   const content = document.querySelector('[data-weather-content]');
   content.replaceChildren();
   const grid = document.createElement('div'); grid.className = 'weather-days';
   const today = new Intl.DateTimeFormat('sv-SE',{timeZone:'America/Sao_Paulo',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
   const upcoming = data.days.filter(day => day.date >= today);
   if (!upcoming.length) throw new Error('Expired forecast');
   for (const day of upcoming.slice(0,3)) {
    const card = document.createElement('div'); card.className = 'weather-day';
    const date = new Date(day.date+'T12:00:00-03:00');
    const title = document.createElement('b'); title.textContent = new Intl.DateTimeFormat(locale,{weekday:'short',day:'2-digit',month:'2-digit',timeZone:'America/Sao_Paulo'}).format(date);
    const icon = document.createElement('img'); icon.className = 'weather-day-icon'; icon.src = '/assets/icons-3d/' + weatherSymbol(day) + '.svg'; icon.alt = ''; icon.width = 40; icon.height = 40;
    const temperature = document.createElement('span'); temperature.textContent = `${day.min}° – ${day.max}°C`;
    const rain = document.createElement('span'); rain.textContent = `${strings.rain}: ${day.rain_probability}%`;
    card.append(title,icon,temperature,rain); grid.append(card);
   }
   const note = document.createElement('p'); note.textContent = strings.region;
   const updated = document.createElement('p'); updated.textContent = `${strings.updated} ${new Intl.DateTimeFormat(locale,{dateStyle:'short',timeStyle:'short',timeZone:'America/Sao_Paulo'}).format(new Date(data.updated_at))}`;
   const refresh = document.createElement('p'); refresh.textContent = strings.refresh;
   content.append(grid,note,updated,refresh);
   const old = Date.now()-Date.parse(data.updated_at)>24*60*60*1000;
   if (old || data.liveCheckFailed) { const warning=document.createElement('p'); warning.textContent=strings.stale; content.append(warning); }
   for (const summary of document.querySelectorAll('[data-weather-summary]')) summary.textContent = old ? strings.stale : `${upcoming[0].min}° – ${upcoming[0].max}°C`;
   for (const holder of document.querySelectorAll('[data-weather-icon]')) {
    const symbol=weatherSymbol(upcoming[0]);
    holder.querySelector('image')?.setAttribute('href','/assets/icons-3d/'+symbol+'.svg');
    holder.querySelector('svg')?.setAttribute('data-symbol',symbol);
   }
   return data;
  }).catch(() => {
   weatherRequest = null;
   const content=document.querySelector('[data-weather-content]');
   if (content) content.textContent = strings.unavailable;
   for (const summary of document.querySelectorAll('[data-weather-summary]')) summary.textContent = strings.unavailable;
  });
  return weatherRequest;
 }
 document.querySelector('[data-weather-open]')?.addEventListener('click', () => { weatherDialog?.showModal(); loadWeather(); });
 document.querySelector('[data-weather-close]')?.addEventListener('click', () => weatherDialog.close());
 if (document.querySelector('[data-weather-summary]')) {
  loadWeather(true);
  window.addEventListener('pageshow', event => {if (event.persisted) loadWeather(true);});
  setInterval(() => { if (document.visibilityState === 'visible') loadWeather(); }, weatherRefreshMs);
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible') loadWeather(); });
 }
})();

(() => {
 'use strict';
 if (location.pathname.startsWith('/preview-')) return;
 const desktop=matchMedia('(min-width:1101px), (min-width:641px) and (orientation:landscape)');
 const sync=()=>{document.documentElement.setAttribute('data-guide-layout','');document.documentElement.toggleAttribute('data-desktop-frame',desktop.matches);document.documentElement.toggleAttribute('data-fluid-frame',!desktop.matches);};
 desktop.addEventListener('change',sync);
 window.addEventListener('resize',sync);
 window.addEventListener('pageshow',sync);
 sync();
})();

(() => {
 'use strict';
 if (location.pathname.startsWith('/preview-')) return;
 const heading=document.querySelector('h1');
 const contact=document.querySelector('.site-contact-corner');
 if (!heading || !contact) return;
 const desktop=matchMedia('(min-width:1101px), (min-width:641px) and (orientation:landscape)');
 const originalMaxWidth=heading.style.maxWidth;
 const container=heading.parentElement;
 const cover=document.body.classList.contains('home-page');
 const reservation=document.querySelector('.home-cover-cta');
 const reference=cover ? document.querySelector('[data-cover-clock]') || heading : heading;
 if (!cover) {
  const row=document.createElement('div');row.className='guide-heading-row';
  heading.before(row);row.append(heading);
 }
 document.body.dataset.whatsappTitle='';
 let frame;
 let positioned=false;
 let rail;
 const originalParent=contact.parentElement;
 function moveContact(top) {
  contact.style.setProperty('top','0px','important');
  contact.style.setProperty('bottom','auto','important');
  contact.style.translate=`0 ${top}px`;
 }
 function nativeContact(anchor) {
  if (!rail) {
   rail=document.createElement('div');rail.className='whatsapp-scroll-rail';
   document.body.append(rail);rail.append(contact);
  }
  for (const name of ['top','bottom','translate','transition']) contact.style.removeProperty(name);
  const r=anchor.getBoundingClientRect();
  const top=window.scrollY+r.top+(r.height-contact.offsetHeight)/2;
  const toolbar=document.querySelector('.site-toolbar,.main-html-topbar');
  const minimum=(toolbar?.getBoundingClientRect().bottom || 0)+12;
  rail.style.top=`${top}px`;
  rail.style.height=`${Math.max(contact.offsetHeight,document.documentElement.scrollHeight-top-32)}px`;
  rail.style.setProperty('--contact-sticky-top',`${minimum}px`);
 }
 function align() {
  if (!desktop.matches) {
   contact.style.visibility='visible';
   if (!cover || matchMedia('(max-width:640px)').matches) nativeContact(cover ? reservation || heading : heading);
   else if (rail) {originalParent.append(contact);rail.remove();rail=null;}
   if (originalMaxWidth) heading.style.maxWidth=originalMaxWidth;
   else heading.style.removeProperty('max-width');
   return;
  }
  if (rail) {originalParent.append(contact);rail.remove();rail=null;}
  const scale=Number(document.documentElement.dataset.guideScale)||1;
  const box=element=>{const r=element.getBoundingClientRect();return {left:r.left/scale,y:r.y/scale,width:r.width/scale,height:r.height/scale,bottom:r.bottom/scale};};
  const parent=box(container);
  const padding=getComputedStyle(container);
  const button=box(contact);
  const inner=parent.width-parseFloat(padding.paddingLeft)-parseFloat(padding.paddingRight);
  if (desktop.matches && !cover) {
   const available=2*(button.left-(parent.left+parent.width/2)-12);
   const width=`${Math.max(48,Math.min(inner*.9,available))}px`;
   if (heading.style.maxWidth!==width) heading.style.maxWidth=width;
  } else if (originalMaxWidth) heading.style.maxWidth=originalMaxWidth;
  else heading.style.removeProperty('max-width');
  const title=box(reference);
  const dividerElement=cover && desktop.matches ? document.querySelector('.home-menu-rule') : null;
  const divider=dividerElement ? box(dividerElement) : null;
  const top=divider ? divider.bottom-button.height : title.y+(title.height-button.height)/2;
  const toolbar=document.querySelector('.site-toolbar,.main-html-topbar');
  const toolbarBottom=toolbar ? box(toolbar).bottom : 0;
  const contactTop=!cover ? Math.max(top,toolbarBottom+12) : top;
  moveContact(contactTop);
  contact.style.visibility=!cover || top >= toolbarBottom-(cover ? 4 : 0) ? 'visible' : 'hidden';
 }
 function schedule(){if(frame)return;frame=requestAnimationFrame(()=>{frame=null;align();});}
 const observer=new ResizeObserver(schedule);
 for(const e of new Set([heading,reference,contact,container,heading.parentElement,...(reservation ? [reservation] : [])]))observer.observe(e);
 window.addEventListener('resize',schedule);
 window.addEventListener('pageshow',schedule);
 desktop.addEventListener('change',schedule);
 document.addEventListener('scroll',()=>{if(desktop.matches)schedule();},{capture:true,passive:true});
 document.fonts?.ready.then(schedule);
 // Align before the first animation frame, including on busy tablet browsers.
 align();
})();

/* Keep standalone map pins beside their labels, aligned within each list column.
   Website/map pairs retain their approved compact columns. */
(() => {
 'use strict';
 const links=[...document.querySelectorAll('.geo-map-link:not(.phone-activity-map)')]
  .filter(link=>!link.closest('.place-locations'));
 if (!links.length) return;
 let frame;
 function align() {
  const scale=Number(document.documentElement.dataset.guideScale)||1;
  const parents=new Map();
  for (const link of links) link.style.removeProperty('--geo-label-width');
  for (const link of links) {
   const rect=link.getBoundingClientRect();
   if (!rect.width || !rect.height) continue;
   const label=link.querySelector(':scope>.geo-map-label');
   const actions=link.querySelector(':scope>.geo-map-actions');
   if (!label || !actions) continue;
   const row=getComputedStyle(link);
   const previous=label.style.whiteSpace;
   label.style.whiteSpace='nowrap';
   const range=document.createRange();range.selectNodeContents(label);
   const width=Math.ceil(range.getBoundingClientRect().width/scale)+1;
   label.style.whiteSpace=previous;
   const available=Math.max(0,link.clientWidth-parseFloat(row.paddingLeft)-parseFloat(row.paddingRight)-actions.getBoundingClientRect().width/scale-8);
   const columns=parents.get(link.parentElement)||new Map();
   parents.set(link.parentElement,columns);
   const column=Math.round(rect.left/scale);
   const entries=columns.get(column)||[];
   columns.set(column,entries);
   entries.push({link,width,available,actions:actions.getBoundingClientRect().width/scale});
  }
  for (const columns of parents.values()) for (const entries of columns.values()) {
   const width=Math.max(...entries.map(entry=>entry.width));
   const actionWidth=Math.max(...entries.map(entry=>entry.actions));
   for (const entry of entries) {
    entry.link.style.setProperty('--geo-actions-width',`${actionWidth}px`);
    const value=`${Math.min(width,entry.available)}px`;
    if(entry.link.style.getPropertyValue('--geo-label-width')!==value) entry.link.style.setProperty('--geo-label-width',value);
   }
  }
 }
 function schedule(){cancelAnimationFrame(frame);frame=requestAnimationFrame(align);}
 const observer=new ResizeObserver(schedule);
 for (const parent of new Set(links.map(link=>link.parentElement))) observer.observe(parent);
 window.addEventListener('resize',schedule);
 window.addEventListener('pageshow',schedule);
 document.fonts?.ready.then(schedule);
 align();
})();
