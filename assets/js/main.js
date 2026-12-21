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
  // ---------- /book/ instant quote → details → Acuity calendar (pre-filled) ----------
  var qb=document.querySelector('[data-quote]');
  if(qb){
    var C=JSON.parse(qb.getAttribute('data-quote')),LS='hah_quote_v1';
    var $=function(sel){return qb.querySelector(sel)};
    var form=$('#qx-form'),cal=document.getElementById('booking-calendar'),frame=cal&&cal.querySelector('iframe');
    var nextBtn=$('[data-q-next]'),backBtn=$('[data-q-back]');
    var NAMES={1:'Step 1 of 3 · Guests & extras',2:'Step 2 of 3 · Your details',3:'Step 3 of 3 · Pick your date'};
    var money=function(n){return '$'+n.toLocaleString('en-US')};
    var q=function(k){var el=$('.qx-in[data-key="'+k+'"]');return Math.max(0,parseInt(el&&el.value,10)||0)};
    var step=1,last=null,sent=null,contact=null;
    var editwrap=$('[data-q-editwrap]'),editor=$('[data-q-editor]'),edittg=$('[data-q-edittg]'),upd=$('[data-q-upd]');
    var quoteText=function(r){return 'Quote '+money(r.total)+': '+r.adults+' adults, '+r.kids+' kids (3-12), '+r.under3+' under 3'+(r.extras.length?'; '+r.extras.join(', '):'')};
    var doneText=function(r){return '<b>'+money(r.total)+'</b> estimate · '+r.adults+' adults'+(r.kids?', '+r.kids+' kids':'')+(r.under3?', '+r.under3+' under 3':'')+(r.extras.length?' · '+r.extras.join(', '):'')+(contact?' · '+contact.firstName:'')};
    var editBtn=$('[data-q-edit]');var setEdit=function(open){editor.hidden=!open;edittg.setAttribute('aria-expanded',open);edittg.innerHTML=open?'<span aria-hidden="true">✕</span> Done editing':'<span aria-hidden="true">✎</span> Edit guests &amp; extras <em>Change</em>';if(editBtn){editBtn.setAttribute('aria-expanded',open);editBtn.innerHTML=open?'<span aria-hidden="true">✕</span> Done editing':'<span aria-hidden="true">✎</span> Edit quote'}};
    var calc=function(){
      var a=q('adults'),k=q('kids'),u=q('under3'),food=a*C.adult+k*C.kid,lines=[],extras=[],add=0;
      if(a)lines.push([a+' adult'+(a>1?'s':'')+' × $'+C.adult,money(a*C.adult)]);
      if(k)lines.push([k+' kid'+(k>1?'s':'')+' × $'+C.kid,money(k*C.kid)]);
      if(u)lines.push([u+' under 3','Free']);
      if(food<C.min)lines.push(['$'+C.min+' event minimum','+'+money(C.min-food)]);
      C.upgrades.concat(C.apps).forEach(function(it){var n=q(it[0]);if(n){add+=n*it[2];lines.push([it[1]+' × '+n,'+'+money(n*it[2])]);extras.push(it[1]+' x'+n)}});
      lines.push(['Travel fee (≤'+C.travelMiles+' mi)','+'+money(C.travel)]);
      var total=Math.max(food,C.min)+add+C.travel,payers=a+k;
      return {adults:a,kids:k,under3:u,guests:a+k+u,extras:extras,lines:lines,total:total,pp:payers?Math.round(total/payers):0};
    };
    var render=function(){
      var r=calc();last=r;
      $('[data-q-lines]').innerHTML=r.lines.map(function(l){return '<li><span>'+l[0]+'</span><b>'+l[1]+'</b></li>'}).join('');
      $('[data-q-total]').textContent=money(r.total);
      $('[data-q-bartotal]').textContent=money(r.total);
      $('[data-q-pp]').textContent=r.pp?'About '+money(r.pp)+' per paying guest':'';
      $('[data-q-deposit]').hidden=!(r.guests>C.depositOver);
      qb.querySelectorAll('[data-mv]').forEach(function(o){o.textContent=q(o.dataset.mv)});
      if(step===3){$('[data-q-done]').innerHTML=doneText(r);upd.hidden=!sent||quoteText(r)===sent}
      return r;
    };
    var save=function(extra){try{var d=JSON.parse(localStorage.getItem(LS)||'{}');qb.querySelectorAll('.qx-in').forEach(function(el){d[el.dataset.key]=el.value});if(extra)Object.assign(d,extra);localStorage.setItem(LS,JSON.stringify(d))}catch(e){}};
    var go=function(n,noScroll){
      step=n;qb.dataset.step=n;
      $('[data-panel="1"]').hidden=n!==1;form.hidden=n!==2;
      $('.qx-body').hidden=n===3;$('.qx-done').hidden=n!==3;
      qb.querySelectorAll('.qx-prog span').forEach(function(sp,i){sp.className=i<n?'on':''});
      $('[data-q-stepname]').textContent=NAMES[n];
      backBtn.hidden=n!==2;
      editwrap.hidden=n===1;
      if(n===2){$('[data-q-slot2]').appendChild(editwrap);setEdit(window.innerWidth>900)}
      if(n===3){$('[data-q-slot3]').appendChild(editwrap);setEdit(false)}
      nextBtn.hidden=n===3;
      var narrow=window.innerWidth<560;
      nextBtn.textContent=n===1?(narrow?'Continue →':'Continue: your details →'):(narrow?'See dates →':'See available dates →');
      if(n===3)render();
      if(!noScroll)qb.scrollIntoView({behavior:'smooth',block:'start'});
    };
    var showCal=function(url,note){
      if(!cal)return;
      cal.hidden=false;
      var skp=document.querySelector('.qx-skip');if(skp)skp.hidden=true;
      if(frame&&frame.getAttribute('src')!==url)frame.setAttribute('src',url);
      var nt=cal.querySelector('[data-q-calnote]');if(nt&&note)nt.textContent=note;
      setTimeout(function(){cal.scrollIntoView({behavior:'smooth',block:'start'})},60);
    };
    // restore a returning visitor's quote + details
    try{var saved=JSON.parse(localStorage.getItem(LS)||'{}');
      qb.querySelectorAll('.qx-in').forEach(function(el){if(saved[el.dataset.key]!=null)el.value=saved[el.dataset.key]});
      Array.prototype.forEach.call(form.elements,function(el){if(el.name&&saved['c_'+el.name])el.value=saved['c_'+el.name]});
    }catch(e){}
    qb.addEventListener('click',function(e){
      var m=e.target.closest('[data-m]');
      if(m){var mi=$('.qx-in[data-key="'+m.dataset.m+'"]');if(mi){var mmx=parseInt(mi.max,10)||200;mi.value=Math.min(mmx,Math.max(0,(parseInt(mi.value,10)||0)+Number(m.dataset.step)));render();save()}return}
      var b=e.target.closest('.qx-btn');if(!b)return;
      var i=b.parentElement.querySelector('.qx-in'),mx=parseInt(i.max,10)||200;
      i.value=Math.min(mx,Math.max(0,(parseInt(i.value,10)||0)+Number(b.dataset.step)));
      render();save();
    });
    qb.querySelectorAll('.qx-in').forEach(function(el){el.addEventListener('input',function(){render();save()})});
    var submit=function(){
      var v={},ok=true;
      Array.prototype.forEach.call(form.elements,function(el){if(!el.name)return;v[el.name]=el.value.trim();
        var bad=el.required&&(!v[el.name]||(el.type==='email'&&!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v[el.name])));
        el.classList.toggle('bad',bad);if(bad)ok=false});
      $('[data-q-err]').hidden=ok;
      if(!ok){var b=form.querySelector('.bad');if(b)b.focus();return}
      var c={};Object.keys(v).forEach(function(k){c['c_'+k]=v[k]});save(c);
      contact=v;
      var r=sendQuote(false);
      track('quote_submitted',{value:r.total,currency:'USD',guests:r.guests});
      go(3,true);
      showCal(calUrl(r),'Thanks, '+v.firstName+'! Your details are already filled in. Choose a time, add your email and confirm.');
    };
    var sendQuote=function(isUpdate){
      var r=render(),v=contact,gm=document.cookie.match(/(?:^|; )gclid=([^;]+)/);
      sent=quoteText(r);
      var lead=Object.assign({},v,{adults:r.adults,kids:r.kids,under3:r.under3,extras:r.extras,total:r.total,quote:(isUpdate?'UPDATED ':'')+sent,page:location.href,gclid:gm?decodeURIComponent(gm[1]):''});
      try{fetch('/api/lead',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(lead),keepalive:true}).catch(function(){})}catch(err){}
      return r;
    };
    var calUrl=function(r){
      var v=contact,quoteTxt=quoteText(r);
      var F=C.fields,P=[['firstName',v.firstName],['lastName',v.lastName],['phone',v.phone],['email',v.email],
        ['field:'+F.address,v.address],['field:'+F.adults,String(r.adults)],
        ['field:'+F.kids,r.kids+(r.under3?' (plus '+r.under3+' under 3, free)':'')],
        ['field:'+F.event,(v.event?v.event+' | ':'')+quoteTxt],['field:'+F.allergies,v.allergies||'']];
      return C.acuity+P.filter(function(x){return x[1]}).map(function(x){return '&'+x[0]+'='+encodeURIComponent(x[1])}).join('');
    };
    nextBtn.addEventListener('click',function(){
      if(step===1){
        var r=render();
        if(!r.adults&&!r.kids){$('.qx-in[data-key="adults"]').focus();return}
        go(2);track('quote_next',{value:r.total,guests:r.guests});
        var f=form.querySelector('input');if(f)setTimeout(function(){f.focus({preventScroll:true})},350);
      }else if(step===2){submit()}
    });
    form.addEventListener('submit',function(e){e.preventDefault();submit()});
    backBtn.addEventListener('click',function(){go(1)});
    $('[data-q-edit]').addEventListener('click',function(){setEdit(editor.hidden)});
    edittg.addEventListener('click',function(){setEdit(editor.hidden)});
    $('[data-q-update]').addEventListener('click',function(){
      if(!contact)return;
      var r=sendQuote(true);upd.hidden=true;setEdit(false);
      track('quote_updated',{value:r.total,currency:'USD',guests:r.guests});
      showCal(calUrl(r),'Updated! Your new numbers are filled in. Choose a time, add your email and confirm.');
    });
    var sk=document.querySelector('[data-q-skip]');
    if(sk)sk.addEventListener('click',function(){track('quote_skip',{});showCal(C.acuity,'Pick an available date and time, then fill in your party details.')});
    render();go(1,true);
  }

})();
