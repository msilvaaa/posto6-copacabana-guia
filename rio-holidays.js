(()=>{
 const node=document.querySelector('[data-rio-holidays]');if(!node)return;
 const data=JSON.parse(node.dataset.calendar),lang=document.documentElement.lang.slice(0,2),locale={pt:'pt-BR',en:'en-GB',es:'es-ES'}[lang];
 const labels={pt:{month:'Neste mês',week:'Nesta semana',empty:'',pending:'Calendário deste mês ainda não disponível.',national:'Nacional',state:'Estadual',municipal:'Municipal',federal:'Federal'},en:{month:'This month',week:'This week',empty:'',pending:'This month’s calendar is not available yet.',national:'National',state:'State',municipal:'Municipal',federal:'Federal'},es:{month:'Este mes',week:'Esta semana',empty:'',pending:'El calendario de este mes aún no está disponible.',national:'Nacional',state:'Estatal',municipal:'Municipal',federal:'Federal'}}[lang];
 const pending=document.createElement('small');node.append(pending);
 function render(){
  const parts=new Intl.DateTimeFormat('en-CA',{timeZone:data.timezone,year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date());const get=t=>parts.find(p=>p.type===t).value;const iso=get('year')+'-'+get('month')+'-'+get('day');const date=new Date(iso+'T12:00:00Z');
  const start=new Date(date);start.setUTCDate(start.getUTCDate()-(start.getUTCDay()+6)%7);const end=new Date(start);end.setUTCDate(end.getUTCDate()+6);const key=d=>d.toISOString().slice(0,10);
  pending.textContent=data.optional_verified_years?.includes(get('year'))?'':{pt:'Pontos facultativos deste ano ainda não verificados.',en:'Optional days off for this year have not yet been verified.',es:'Los días opcionales de este año aún no se han verificado.'}[lang];
  const month=iso.slice(0,7),events=data.holidays.filter(h=>h.date.startsWith(month));
  node.querySelector('[data-holiday-month]').textContent=labels.month+' · '+new Intl.DateTimeFormat(locale,{month:'long',year:'numeric',timeZone:'UTC'}).format(date);
  const list=node.querySelector('[data-holiday-list]');list.replaceChildren();
  if(!data.prepared_for.includes(month)){node.querySelector('[data-holiday-week]').textContent=labels.pending;return;}
  for(const event of events){const li=document.createElement('li');const extra=event.kind==='optional'?({pt:' · Ponto facultativo',en:' · Optional day off',es:' · Día opcional'}[lang]+(event.hours==='after13'?{pt:' após as 13h',en:' after 1 pm',es:' después de las 13h'}[lang]:event.hours==='until14'?{pt:' até as 14h',en:' until 2 pm',es:' hasta las 14h'}[lang]:'')):'';li.textContent=event.date.slice(8,10)+'/'+event.date.slice(5,7)+' · '+event.name[lang]+(event.scope==='federal'?'':' · '+labels[event.scope]);if(extra){const detail=document.createElement('small');detail.textContent=extra.replace(/^ · /,'');li.append(detail);}list.append(li);}
  const weekly=data.holidays.filter(h=>h.date>=key(start)&&h.date<=key(end));const summary=node.querySelector('[data-holiday-week]');summary.textContent=weekly.length?labels.week+' · '+weekly.map(h=>h.name[lang]).join(' · '):labels.empty;summary.hidden=!summary.textContent;
 }
 function alignHeadings(){
  const panel=node.closest('.native-panel'),reference=panel.querySelector('.native-card:has(.native-icon.parking) h2');if(!reference)return;
  const range=document.createRange();range.selectNodeContents(reference);const x=range.getBoundingClientRect().left;
  for(const heading of panel.querySelectorAll('.centered-stay-copy:has(.native-icon:empty) h2,.rio-holidays h2')){
   const card=heading.closest('.native-card');heading.style.setProperty('--stay-heading-offset',Math.max(0,x-card.getBoundingClientRect().left)+'px');
  }
 }
 const panel=node.closest('.native-panel');new ResizeObserver(alignHeadings).observe(panel);window.addEventListener('resize',alignHeadings);document.fonts.ready.then(alignHeadings);requestAnimationFrame(alignHeadings);
 render();setInterval(render,60000);document.addEventListener('visibilitychange',()=>{if(!document.hidden)render();});
})();
