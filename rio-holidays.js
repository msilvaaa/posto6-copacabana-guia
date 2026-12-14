(()=>{
 const node=document.querySelector('[data-rio-holidays]');if(!node)return;
 const data=JSON.parse(node.dataset.calendar),lang=document.documentElement.lang.slice(0,2),locale={pt:'pt-BR',en:'en-GB',es:'es-ES'}[lang];
 const labels={pt:{month:'Feriados em',week:'Nesta semana',empty:'',pending:'Calendário deste mês ainda não disponível.',national:'Nacional',state:'Estadual',municipal:'Municipal',federal:'Federal'},en:{month:'Public holidays in',week:'This week',empty:'',pending:'This month’s calendar is not available yet.',national:'National',state:'State',municipal:'Municipal',federal:'Federal'},es:{month:'Feriados en',week:'Esta semana',empty:'',pending:'El calendario de este mes aún no está disponible.',national:'Nacional',state:'Estatal',municipal:'Municipal',federal:'Federal'}}[lang];
 const previewMonth=document.createElement('p');previewMonth.className='holiday-month';previewMonth.hidden=true;const previewList=document.createElement('ul');previewList.dataset.holidayList='';previewList.hidden=true;node.append(previewMonth,previewList);
 const pending=document.createElement('small');node.append(pending);
 function render(){
  const parts=new Intl.DateTimeFormat('en-CA',{timeZone:data.timezone,year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date());const get=t=>parts.find(p=>p.type===t).value;const iso=get('year')+'-'+get('month')+'-'+get('day');const date=new Date(iso+'T12:00:00Z');
  const start=new Date(date);start.setUTCDate(start.getUTCDate()-(start.getUTCDay()+6)%7);const end=new Date(start);end.setUTCDate(end.getUTCDate()+6);const key=d=>d.toISOString().slice(0,10);

  const month=iso.slice(0,7),events=data.holidays.filter(h=>h.date.startsWith(month)&&h.date>=iso);
  node.querySelector('[data-holiday-month]').textContent=labels.month+' '+new Intl.DateTimeFormat(locale,{month:'long',year:'numeric',timeZone:'UTC'}).format(date);
  const list=node.querySelector('[data-holiday-list]');list.replaceChildren();
  if(!data.prepared_for.includes(month)){node.querySelector('[data-holiday-week]').textContent=labels.pending;return;}
  fillList(list,events,true);

  const tomorrow=new Date(date);tomorrow.setUTCDate(tomorrow.getUTCDate()+1);
  const nextMonth=key(tomorrow).slice(0,7),showNext=nextMonth!==month&&data.prepared_for.includes(nextMonth);
  previewMonth.hidden=previewList.hidden=!showNext;previewList.replaceChildren();
  const unverified=[get('year'),...(showNext?[nextMonth.slice(0,4)]:[])].filter(year=>!data.optional_verified_years?.includes(year));pending.textContent=unverified.length?{pt:'Pontos facultativos de '+[...new Set(unverified)].join(', ')+' ainda não verificados.',en:'Optional days off for '+[...new Set(unverified)].join(', ')+' have not yet been verified.',es:'Los días opcionales de '+[...new Set(unverified)].join(', ')+' aún no se han verificado.'}[lang]:'';
  if(showNext){previewMonth.textContent=labels.month+' '+new Intl.DateTimeFormat(locale,{month:'long',year:'numeric',timeZone:'UTC'}).format(tomorrow);fillList(previewList,data.holidays.filter(h=>h.date.startsWith(nextMonth)));}
  const weekly=data.holidays.filter(h=>h.date>=iso&&h.date>=key(start)&&h.date<=key(end));const summary=node.querySelector('[data-holiday-week]');summary.textContent=weekly.length?labels.week+' · '+weekly.map(h=>h.name[lang]).join(' · '):labels.empty;summary.hidden=!summary.textContent;
 }
 function fillList(list,events,remaining=false){
  if(!events.length){const li=document.createElement('li');li.textContent=remaining?{pt:'Não há mais feriados confirmados neste mês.',en:'No more confirmed public holidays this month.',es:'No quedan feriados confirmados este mes.'}[lang]:{pt:'Nenhum feriado confirmado neste mês.',en:'No confirmed public holiday this month.',es:'Ningún feriado confirmado este mes.'}[lang];list.append(li);return;}

  for(const event of events){const li=document.createElement('li');const extra=event.kind==='optional'?((event.scope==='federal'?{pt:' · Ponto facultativo nacional',en:' · National optional day off',es:' · Día opcional nacional'}:{pt:' · Ponto facultativo',en:' · Optional day off',es:' · Día opcional'})[lang]+(event.hours==='after13'?{pt:' após as 13h',en:' after 13:00',es:' después de las 13h'}[lang]:event.hours==='until14'?{pt:' até as 14h',en:' until 14:00',es:' hasta las 14h'}[lang]:'')):'';li.textContent=event.date.slice(8,10)+'/'+event.date.slice(5,7)+' · '+event.name[lang]+(event.scope==='federal'?'':' · '+labels[event.scope]);if(extra){const detail=document.createElement('small');detail.textContent=extra.replace(/^ · /,'');li.append(detail);}list.append(li);}
 }
 function alignHeadings(){
  const panel=node.closest('.native-panel'),reference=panel.querySelector('.native-card:has(.native-icon.parking) h2')||panel.querySelector('.activities-topic-panel:not([hidden]) .native-card h2');if(!reference)return;
  const range=document.createRange();range.selectNodeContents(reference);let x=range.getBoundingClientRect().left;
  const sightseeing=panel.querySelector('#activities-panel-0');
  if(sightseeing){
   const visible=panel.querySelector('.activities-topic-panel:not([hidden])');
   const copy=sightseeing.cloneNode(true);copy.hidden=false;copy.inert=true;copy.removeAttribute('id');copy.setAttribute('aria-hidden','true');
   copy.style.cssText=`position:absolute;visibility:hidden;pointer-events:none;display:flow-root;width:${visible.clientWidth}px;min-height:0;`;
   panel.append(copy);const title=copy.querySelector('.native-card h2');
   range.selectNodeContents(title);x=visible.getBoundingClientRect().left+range.getBoundingClientRect().left-copy.getBoundingClientRect().left;copy.remove();
  }
  for(const card of panel.querySelectorAll('.centered-stay-copy,.rio-holidays')){
   card.style.setProperty('--stay-heading-offset',Math.max(0,(x-card.getBoundingClientRect().left)*card.offsetWidth/card.getBoundingClientRect().width)+'px');
  }
 }
 for(const topic of document.querySelectorAll('.activities-topic-panel'))new MutationObserver(()=>requestAnimationFrame(alignHeadings)).observe(topic,{attributes:true,attributeFilter:['hidden']});
 const panel=node.closest('.native-panel');new ResizeObserver(alignHeadings).observe(panel);window.addEventListener('resize',alignHeadings);document.fonts.ready.then(alignHeadings);requestAnimationFrame(alignHeadings);
 render();setInterval(render,60000);document.addEventListener('visibilitychange',()=>{if(!document.hidden)render();});
})();
