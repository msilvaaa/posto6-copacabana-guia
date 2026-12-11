(()=>{
 if(!('serviceWorker' in navigator)||!/^https?:$/.test(location.protocol))return;
 const lang=document.documentElement.lang?.slice(0,2)||'pt';
 const text={pt:{loading:'Salvando guia offline…',ready:'Guia disponível offline ✓',retry:'Salvar guia offline',missing:'Sem conexão · guia ainda não salvo.',offline:'Offline · dados salvos; serviços externos precisam de internet.'},en:{loading:'Saving offline guide…',ready:'Guide available offline ✓',retry:'Save offline guide',missing:'No connection · guide not saved yet.',offline:'Offline · saved data; external services need internet.'},es:{loading:'Guardando guía offline…',ready:'Guía disponible offline ✓',retry:'Guardar guía offline',missing:'Sin conexión · guía aún no guardada.',offline:'Sin conexión · datos guardados; servicios externos requieren internet.'}}[lang];if(!text)return;
 const box=document.createElement('div');box.style.cssText='position:fixed;bottom:8px;left:8px;z-index:10000;max-width:min(240px,65vw);font:11px/1.3 Arial,sans-serif;padding:6px 9px;border-radius:8px;color:white;background:#0c3b34;box-shadow:0 1px 4px #0003';box.setAttribute('role','status');
 const button=document.createElement('button');button.style.cssText='font:inherit;color:inherit;background:none;border:0;padding:0;cursor:pointer';box.append(button);document.body.append(box);
 let worker,ready=false,timer,refreshTimer,idleRefresh;
 function scheduleDownload(){
  clearTimeout(refreshTimer);
  const schedule=()=>{refreshTimer=setTimeout(()=>{
   if(document.visibilityState!=='visible')return;
   if('requestIdleCallback' in window)idleRefresh=requestIdleCallback(download,{timeout:3000});else download();
  },1500);};
  if(document.readyState==='complete')schedule();else addEventListener('load',schedule,{once:true});
 }
 addEventListener('pagehide',()=>{clearTimeout(refreshTimer);if(idleRefresh)cancelIdleCallback(idleRefresh);});
 function status(){button.textContent=navigator.onLine?(ready?text.ready:text.retry):(ready?text.offline:text.missing);}
 function download(){if(!navigator.onLine){status();return;}if(!ready)button.textContent=text.loading;worker?.postMessage({type:'download',lang});}
 button.onclick=download;
 navigator.serviceWorker.addEventListener('message',event=>{
  const data=event.data||{};
  if(data.type==='ready'){ready=true;status();clearTimeout(timer);if(navigator.onLine)timer=setTimeout(()=>box.hidden=true,5000);}
  if(data.type==='missing')status();
  if(data.type==='progress'){clearTimeout(timer);box.hidden=false;button.textContent=text.loading+' '+Math.round(data.done/data.total*100)+'%';}
  if(data.type==='error'){status();}
 });
 navigator.serviceWorker.register('/sw.js',{scope:'/',updateViaCache:'none'}).then(()=>navigator.serviceWorker.ready).then(reg=>{
  worker=reg.active;worker.postMessage({type:'status',lang});if(navigator.onLine)scheduleDownload();
 }).catch(()=>box.remove());
 addEventListener('offline',()=>{box.hidden=false;status();});addEventListener('online',()=>{box.hidden=false;status();scheduleDownload();});status();
})();
