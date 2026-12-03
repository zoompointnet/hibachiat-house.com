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
  // Quote form: POST to data-endpoint when configured, otherwise open a pre-filled email
  var f=document.querySelector('form.quote');
  if(f){f.addEventListener('submit',function(e){
    e.preventDefault();
    var s=f.querySelector('.form-status'),d=new FormData(f),ep=f.getAttribute('data-endpoint');
    track('generate_lead',{form:'quote',page:location.pathname});
    if(ep){
      s.textContent='Sending…';
      fetch(ep,{method:'POST',body:d,headers:{Accept:'application/json'}}).then(function(r){
        if(!r.ok)throw 0;f.reset();s.textContent='Thank you! We received your request and will reply with a quote shortly.';
      }).catch(function(){s.textContent='Sorry, something went wrong. Please call or text us instead.'});
    }else{
      var lines=[];d.forEach(function(v,k){if(v)lines.push(k+': '+v)});
      location.href='mailto:'+f.getAttribute('data-email')+'?subject='+encodeURIComponent('Hibachi party quote request')+'&body='+encodeURIComponent(lines.join('\n'));
      s.textContent='Your email app should open with your request ready to send.';
    }
  })}
})();
