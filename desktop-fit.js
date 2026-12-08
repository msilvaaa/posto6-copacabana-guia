(() => {
 'use strict';
 if (location.pathname.startsWith('/preview-')) return;
 const root=document.documentElement;
 const tablet=matchMedia('(min-width:641px) and (max-width:1100px) and (orientation:portrait) and (hover:none) and (pointer:coarse), (min-width:641px) and (max-width:1400px) and (min-height:641px) and (orientation:landscape) and (hover:none) and (pointer:coarse)');
 const home=/^\/(?:pt|en|es)\/?$/.test(location.pathname);
 const desktop=matchMedia('(min-width:1101px), (min-width:641px) and (orientation:landscape)');
 function fit() {
  const tabletHome=home&&tablet.matches;
  root.toggleAttribute('data-tablet-home',tabletHome);
  const desktopLayout=desktop.matches||tabletHome;
  root.setAttribute('data-guide-layout','');
  root.toggleAttribute('data-desktop-frame',desktopLayout);
  root.toggleAttribute('data-fluid-frame',!desktopLayout);
  if (!desktopLayout) {
   root.style.removeProperty('zoom');
   for (const name of ['--desktop-frame-width','--desktop-frame-height','--desktop-frame-side']) root.style.removeProperty(name);
   delete root.dataset.guideScale;
   return;
  }
  // Grow the approved 1440 × 900 composition uniformly to use the available screen.
  const scale=tabletHome?innerWidth/1440:Math.max(1,Math.min(innerWidth/1440,innerHeight/900));
  if(tabletHome)root.style.setProperty('--tablet-home-scale',String(scale));else root.style.removeProperty('--tablet-home-scale');
  root.style.zoom=String(scale);
  root.dataset.guideScale=String(scale);
  root.style.setProperty('--desktop-frame-width',`${innerWidth/scale}px`);
  root.style.setProperty('--desktop-frame-height',`${innerHeight/scale}px`);
  root.style.setProperty('--desktop-frame-side','0px');
 }
 window.addEventListener('resize',fit);
 window.addEventListener('pageshow',fit);
 desktop.addEventListener('change',fit);
 tablet.addEventListener('change',fit);
 fit();
})();
