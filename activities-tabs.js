(() => {
 const bar=document.querySelector('.activities-topic-tabs');
 if (!bar) return;
 const visualTabs=[...bar.querySelectorAll('[data-activities-topic]')];
 const tabs=[...visualTabs].sort((a,b)=>Number(a.dataset.activitiesTopic)-Number(b.dataset.activitiesTopic));
 const panels=[...document.querySelectorAll('.activities-topic-panel')];
 // Reserve the More flavours height so the delivery notice stays in one place.
 const holidayReference=bar.getAttribute('data-holiday-reference');
 const deliveryReference=bar.getAttribute('data-delivery-reference') ?? holidayReference;
 function alignDelivery() {
  if (deliveryReference===null) return;
  const reference=panels[Number(deliveryReference)];
  if (!reference) return;
  const parent=reference.parentElement;
  let height=0;
  for (const source of holidayReference!==null ? panels : [reference]) {
  const measure=source.cloneNode(true);
  measure.hidden=false;
  measure.removeAttribute('id');
  measure.setAttribute('aria-hidden','true');
  measure.inert=true;
  measure.querySelectorAll('[id]').forEach(node=>node.removeAttribute('id'));
  measure.style.cssText=`position:absolute;visibility:hidden;pointer-events:none;display:flow-root;width:${parent.clientWidth}px;min-height:0;`;
  parent.append(measure);
  height=Math.max(height,measure.offsetHeight);
  measure.remove();
  }
  panels.forEach(panel=>{panel.style.display='flow-root';panel.style.minHeight=`${height}px`;});
 }
 function select(index,remember=false,focus=false) {
  if (!tabs[index] || !panels[index]) return;
  tabs.forEach((tab,i)=>{
   const active=i===index;
   tab.setAttribute('aria-selected',String(active));
   tab.tabIndex=active?0:-1;
   if (active) tab.setAttribute('aria-current','page'); else tab.removeAttribute('aria-current');
   panels[i].hidden=!active;
  });
  const photos=[...document.querySelectorAll('[data-topic-photo]')];
  const photoIndex=photos.some(photo=>Number(photo.dataset.topicPhoto)===index)?index:0;
  for (const photo of photos) photo.toggleAttribute('hidden',Number(photo.dataset.topicPhoto)!==photoIndex);
  for (const flag of document.querySelectorAll('.guide-flag')) {
   const destination=flag.getAttribute('data-activities-path-'+index);
   if (destination) flag.href=destination;
  }
  document.title=document.body.dataset.activitiesTitle+' - '+tabs[index].textContent.trim();
  if (remember && new URL(tabs[index].href).pathname!==location.pathname) history.pushState({topic:index},'',tabs[index].href);
  if (focus) tabs[index].focus();
  alignDelivery();
 }
 function current() {return Math.max(0,tabs.findIndex(tab=>new URL(tab.href).pathname===location.pathname));}
 bar.addEventListener('click',event=>{
  const tab=event.target.closest('[data-activities-topic]');
  if (!tab || event.button!==0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  event.preventDefault();select(Number(tab.dataset.activitiesTopic),true);
 });
 bar.addEventListener('keydown',event=>{
  const tab=event.target.closest('[data-activities-topic]');
  if (!tab) return;
  let index=visualTabs.indexOf(tab);
  if (event.key==='ArrowRight') index=(index+1)%tabs.length;
  else if (event.key==='ArrowLeft') index=(index+tabs.length-1)%tabs.length;
  else if (event.key==='Home') index=0;
  else if (event.key==='End') index=tabs.length-1;
  else return;
  event.preventDefault();select(Number(visualTabs[index].dataset.activitiesTopic),true,true);
 });
 window.addEventListener('popstate',()=>select(current()));
 select(current());
 if (deliveryReference!==null) {
  let frame,previousWidth;
  const schedule=()=>{cancelAnimationFrame(frame);frame=requestAnimationFrame(alignDelivery);};
  new ResizeObserver(entries=>{
   const width=entries[0].contentRect.width;
   if (width!==previousWidth) {previousWidth=width;schedule();}
  }).observe(bar.parentElement);
  window.addEventListener('resize',schedule);
  document.fonts?.ready.then(schedule);
 }
})();
