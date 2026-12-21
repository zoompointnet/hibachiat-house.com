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
  // ---------- /book/ instant quote → details → Acuity (pre-filled) ----------
  var qb=document.querySelector('[data-quote]');
  if(qb){
    var C=JSON.parse(qb.getAttribute('data-quote')),LS='hah_quote_v1';
    var p1=qb.querySelector('[data-panel="1"]'),p2=qb.querySelector('[data-panel="2"]'),form=p2;
    var steps=document.querySelectorAll('.q-steps li'),frame=document.querySelector('#booking-calendar iframe');
    var money=function(n){return '$'+n.toLocaleString('en-US')};
    var q=function(k){var el=qb.querySelector('.q-in[data-key="'+k+'"]');return Math.max(0,parseInt(el&&el.value,10)||0)};
    var label=function(k){var el=qb.querySelector('.q-in[data-key="'+k+'"]');return el?el.getAttribute('aria-label'):k};
    var calc=function(){
      var a=q('adults'),k=q('kids'),u=q('under3'),food=a*C.adult+k*C.kid,lines=[],extras=[];
      if(a)lines.push(a+' adult'+(a>1?'s':'')+' × $'+C.adult+' = <b>'+money(a*C.adult)+'</b>');
      if(k)lines.push(k+' kid'+(k>1?'s':'')+' × $'+C.kid+' = <b>'+money(k*C.kid)+'</b>');
      if(u)lines.push(u+' under 3 = <b>Free</b>');
      if(food<C.min)lines.push('$'+C.min+' event minimum applies (+<b>'+money(C.min-food)+'</b>)');
      var add=0;C.upgrades.concat(C.apps).forEach(function(it){var n=q(it[0]);if(n){add+=n*it[2];lines.push(it[1]+' × '+n+' = <b>+'+money(n*it[2])+'</b>');extras.push(it[1]+' x'+n)}});
      lines.push('Travel fee (up to '+C.travelMiles+' miles) = <b>+'+money(C.travel)+'</b>');
      var total=Math.max(food,C.min)+add+C.travel;
      return {adults:a,kids:k,under3:u,guests:a+k+u,extras:extras,lines:lines,total:total};
    };
    var update=function(){
      var r=calc();
      qb.querySelector('[data-q-lines]').innerHTML=r.lines.map(function(l){return '<span>'+l+'</span>'}).join('');
      qb.querySelector('[data-q-total]').textContent=money(r.total);
      qb.querySelector('[data-q-deposit]').hidden=!(r.guests>C.depositOver);
      return r;
    };
    var save=function(extra){try{var d=JSON.parse(localStorage.getItem(LS)||'{}');qb.querySelectorAll('.q-in').forEach(function(el){d[el.dataset.key]=el.value});if(extra)Object.assign(d,extra);localStorage.setItem(LS,JSON.stringify(d))}catch(e){}};
    var show=function(n){
      p1.hidden=n!==1;p2.hidden=n!==2;
      steps.forEach(function(li){li.classList.toggle('on',+li.dataset.s===n);li.classList.toggle('done',+li.dataset.s<n)});
    };
    // restore a returning visitor's quote + details
    try{var saved=JSON.parse(localStorage.getItem(LS)||'{}');
      qb.querySelectorAll('.q-in').forEach(function(el){if(saved[el.dataset.key]!=null)el.value=saved[el.dataset.key]});
      Array.prototype.forEach.call(form.elements,function(el){if(el.name&&saved['c_'+el.name])el.value=saved['c_'+el.name]});
    }catch(e){}
    qb.addEventListener('click',function(e){
      var b=e.target.closest('.q-btn');if(!b)return;
      var i=b.parentElement.querySelector('.q-in'),mx=parseInt(i.max,10)||200;
      i.value=Math.min(mx,Math.max(0,(parseInt(i.value,10)||0)+Number(b.dataset.step)));update();save();
    });
    qb.querySelectorAll('.q-in').forEach(function(el){el.addEventListener('input',function(){update();save()})});
    qb.querySelector('[data-q-next]').addEventListener('click',function(){
      var r=update();
      if(!r.adults&&!r.kids){qb.querySelector('.q-in[data-key="adults"]').focus();return}
      qb.querySelector('[data-q-summary]').innerHTML='<b>'+money(r.total)+'</b> estimated · '+r.adults+' adults'+(r.kids?', '+r.kids+' kids':'')+(r.under3?', '+r.under3+' under 3':'')+(r.extras.length?' · '+r.extras.join(', '):'');
      show(2);track('quote_next',{value:r.total,guests:r.guests});
      var f=form.querySelector('input');if(f)f.focus({preventScroll:true});
      qb.scrollIntoView({behavior:'smooth',block:'start'});
    });
    qb.querySelector('[data-q-back]').addEventListener('click',function(){show(1)});
    form.addEventListener('submit',function(e){
      e.preventDefault();
      var v={},ok=true;
      Array.prototype.forEach.call(form.elements,function(el){if(!el.name)return;v[el.name]=el.value.trim();
        var bad=el.required&&(!v[el.name]||(el.type==='email'&&!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v[el.name])));
        el.classList.toggle('bad',bad);if(bad)ok=false});
      qb.querySelector('[data-q-err]').hidden=ok;
      if(!ok){var b=form.querySelector('.bad');if(b)b.focus();return}
      var r=calc(),gm=document.cookie.match(/(?:^|; )gclid=([^;]+)/);
      var quoteTxt='Quote '+money(r.total)+': '+r.adults+' adults, '+r.kids+' kids (3-12), '+r.under3+' under 3'+(r.extras.length?'; '+r.extras.join(', '):'');
      var c={};Object.keys(v).forEach(function(k){c['c_'+k]=v[k]});save(c);
      var lead=Object.assign({},v,{adults:r.adults,kids:r.kids,under3:r.under3,extras:r.extras,total:r.total,quote:quoteTxt,page:location.href,gclid:gm?decodeURIComponent(gm[1]):''});
      try{fetch('/api/lead',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(lead),keepalive:true}).catch(function(){})}catch(err){}
      track('quote_submitted',{value:r.total,currency:'USD',guests:r.guests});
      var F=C.fields,P=[['firstName',v.firstName],['lastName',v.lastName],['phone',v.phone],['email',v.email],
        ['field:'+F.address,v.address],['field:'+F.adults,String(r.adults)],
        ['field:'+F.kids,r.kids+(r.under3?' (plus '+r.under3+' under 3, free)':'')],
        ['field:'+F.event,(v.event?v.event+' | ':'')+quoteTxt],['field:'+F.allergies,v.allergies||'']];
      var url=C.acuity+P.filter(function(x){return x[1]}).map(function(x){return '&'+x[0]+'='+encodeURIComponent(x[1])}).join('');
      if(frame){frame.src=url}
      show(2);steps.forEach(function(li){li.classList.toggle('on',li.dataset.s==='3');li.classList.toggle('done',li.dataset.s!=='3')});
      var cal=document.getElementById('booking-calendar');if(cal)cal.scrollIntoView({behavior:'smooth',block:'start'});
    });
    var sk=document.querySelector('[data-q-skip]');if(sk)sk.addEventListener('click',function(){track('quote_skip',{})});
    update();
  }

})();
