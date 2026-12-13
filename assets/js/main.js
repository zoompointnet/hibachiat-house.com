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
  // Home page clips: load + play only while on screen (muted), tap the speaker for sound
  var vids=document.querySelectorAll('video[data-video]');
  var still=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  if(vids.length){
    vids.forEach(function(v){
      var b=v.parentNode.querySelector('.snd');
      if(still){v.controls=true;}
      if(b)b.addEventListener('click',function(){
        v.muted=!v.muted;b.textContent=v.muted?'🔇':'🔊';b.setAttribute('aria-pressed',!v.muted);b.setAttribute('aria-label',v.muted?'Turn sound on':'Turn sound off');
        if(!v.muted){vids.forEach(function(o){if(o!==v){o.muted=true;var ob=o.parentNode.querySelector('.snd');if(ob){ob.textContent='🔇';ob.setAttribute('aria-pressed','false');}}});v.play();track('video_sound_on',{video:v.dataset.video});}
      });
    });
    if(!still&&'IntersectionObserver' in window){
      var io=new IntersectionObserver(function(es){es.forEach(function(en){var v=en.target;
        if(en.isIntersecting){var p=v.play();if(p&&p.catch)p.catch(function(){});if(!v.dataset.seen){v.dataset.seen=1;track('video_view',{video:v.dataset.video});}}
        else v.pause();});},{threshold:.5});
      vids.forEach(function(v){io.observe(v)});
    }
  }
})();
