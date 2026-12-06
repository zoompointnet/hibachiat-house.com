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
})();
