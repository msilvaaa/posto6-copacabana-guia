(()=>{
 const current=document.querySelector('meta[name="posto6-release"]')?.content;if(!current)return;
 let checking=false,last=0;
 async function check(){
  if(checking||!navigator.onLine||document.hidden||Date.now()-last<15000)return;
  checking=true;last=Date.now();
  try{
   const url=new URL('/offline-resources.json',location.origin);url.searchParams.set('__release_check',Date.now());
   const response=await fetch(url,{cache:'no-store',headers:{'X-Posto6-Update':'1'}});if(!response.ok)return;
   const release=(await response.json()).release;
   if(release&&release!==current&&sessionStorage.getItem('posto6-last-refresh')!==release){sessionStorage.setItem('posto6-last-refresh',release);location.reload();}
  }catch(_){}finally{checking=false;}
 }
 setTimeout(check,1500);setInterval(check,60000);addEventListener('pageshow',check);addEventListener('online',check);document.addEventListener('visibilitychange',()=>{if(!document.hidden)check();});
})();
