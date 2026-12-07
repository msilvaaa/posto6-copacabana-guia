(()=>{
 const card=document.querySelector('.native-panel:not(:has(.rio-holidays)) .centered-stay-copy:has(.native-icon:empty)');if(!card)return;
 const panel=card.closest('.native-panel'),reference=panel.querySelector('.native-card:not(.centered-stay-copy) h2');if(!reference)return;
 function align(){const range=document.createRange();range.selectNodeContents(reference);card.style.setProperty('--welcome-text-offset',Math.max(0,(range.getBoundingClientRect().left-card.getBoundingClientRect().left)*card.offsetWidth/card.getBoundingClientRect().width)+'px');}
 new ResizeObserver(align).observe(panel);window.addEventListener('resize',align);document.fonts.ready.then(align);requestAnimationFrame(align);
})();
