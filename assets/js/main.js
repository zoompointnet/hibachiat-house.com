(function(){
  var t=document.querySelector('.menu-toggle'),m=document.getElementById('menu');
  if(t&&m){t.addEventListener('click',function(){var o=m.classList.toggle('open');t.setAttribute('aria-expanded',o)})}
  function track(name,p){
    if(window.gtag)gtag('event',name,p);
    if(window.dataLayer)dataLayer.push(Object.assign({event:name},p));
  }
  // Track booking / call / text clicks (works with GA4 gtag or GTM dataLayer if installed later)
  document.addEventListener('click',function(e){
    var a=e.target.closest('a[data-cta]');if(!a)return;
    track('cta_click',{cta:a.getAttribute('data-cta'),page:location.pathname});
  });
  // Hero interactive video: autoplay muted when visible, tap for sound, switch clips
  var hv=document.querySelector('[data-hero-video]');
  if(hv){
    var v=hv.querySelector('video'),play=hv.querySelector('.hv-play'),snd=hv.querySelector('.hv-sound'),tabs=hv.querySelectorAll('.hv-tabs button');
    var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches,userPaused=false;
    function setPlaying(){hv.classList.toggle('is-playing',!v.paused)}
    v.addEventListener('play',setPlaying);v.addEventListener('pause',setPlaying);
    function tryPlay(){var p=v.play();if(p&&p.catch)p.catch(function(){setPlaying()})}
    if('IntersectionObserver' in window && !reduce){
      new IntersectionObserver(function(es){es.forEach(function(en){
        if(en.isIntersecting){if(!userPaused)tryPlay()}else if(!v.paused){v.pause()}
      })},{threshold:.4}).observe(hv);
    }
    play.addEventListener('click',function(){userPaused=false;tryPlay();track('video_play',{video:v.currentSrc,place:'hero'})});
    v.addEventListener('click',function(){if(v.paused){userPaused=false;tryPlay()}else{userPaused=true;v.pause()}});
    snd.addEventListener('click',function(){
      v.muted=!v.muted;snd.setAttribute('aria-pressed',String(!v.muted));
      snd.textContent=v.muted?'🔇 Tap for sound':'🔊 Sound on';
      if(!v.muted&&v.paused){userPaused=false;tryPlay()}
      track('video_sound',{on:!v.muted,place:'hero'});
    });
    tabs.forEach(function(b){b.addEventListener('click',function(){
      if(b.getAttribute('aria-selected')==='true')return;
      tabs.forEach(function(x){x.setAttribute('aria-selected','false')});b.setAttribute('aria-selected','true');
      v.poster=b.getAttribute('data-poster');v.src=b.getAttribute('data-src');v.load();userPaused=false;tryPlay();
      track('video_switch',{video:b.getAttribute('data-name'),place:'hero'});
    })});
  }
  // Gallery: pause other videos when one plays, track plays
  var gv=document.querySelectorAll('.vcard video');
  gv.forEach(function(x){x.addEventListener('play',function(){
    gv.forEach(function(o){if(o!==x)o.pause()});
    track('video_play',{video:x.currentSrc,place:'gallery'});
  })});
  // Gallery lightbox
  var lb=document.querySelector('dialog.lightbox');
  if(lb&&lb.showModal){
    var lbi=lb.querySelector('img');
    document.querySelectorAll('a[data-lightbox]').forEach(function(a){a.addEventListener('click',function(ev){
      ev.preventDefault();var im=a.querySelector('img');lbi.src=a.getAttribute('href');lbi.alt=im?im.alt:'';lb.showModal();
    })});
    lb.querySelector('.lb-close').addEventListener('click',function(){lb.close()});
    lb.addEventListener('click',function(ev){if(ev.target===lb)lb.close()});
  }
})();
