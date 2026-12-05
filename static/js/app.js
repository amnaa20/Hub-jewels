(function(){
  const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
  const csrf=document.querySelector('meta[name=csrf]').content;
  const fine=matchMedia('(hover:hover) and (pointer:fine)').matches;
  const reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
  document.documentElement.classList.add('js');
  const buzz=ms=>{try{navigator.vibrate&&navigator.vibrate(ms)}catch(e){}};
  const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const money=n=>'Rs. '+Number(n).toLocaleString('en-US');

  /* ----- page transition curtain ----- */
  const curtain=$('.curtain');
  window.addEventListener('pageshow',e=>{if(e.persisted){curtain.classList.remove('close')}});
  document.addEventListener('click',e=>{
    const a=e.target.closest('a[href]');
    if(!a||e.defaultPrevented||e.metaKey||e.ctrlKey||e.shiftKey||a.target==='_blank'||a.hasAttribute('download')||a.hasAttribute('data-no-curtain')||a.hasAttribute('data-jump'))return;
    const u=new URL(a.href,location.href);
    if(u.origin!==location.origin||(u.pathname===location.pathname&&u.search===location.search&&u.hash)||a.getAttribute('href').startsWith('#'))return;
    e.preventDefault();
    curtain.classList.add('close');
    setTimeout(()=>{location.href=a.href},380);
  });
  document.addEventListener('submit',e=>{
    const f=e.target; if(f.dataset.noCurtain!==undefined||f.id==='shopf')return;
    curtain.classList.add('close');
  });

  /* ----- toast ----- */
  const toast=$('.toast'); let tt;
  window.showToast=(m,err)=>{toast.textContent=m;toast.classList.toggle('err',!!err);toast.classList.add('show');clearTimeout(tt);tt=setTimeout(()=>toast.classList.remove('show'),2400)};

  /* ----- images: fade in, fall back to a drawn picture if a link is broken ----- */
  document.addEventListener('load',e=>{if(e.target.tagName==='IMG')e.target.classList.add('ld')},true);
  document.addEventListener('error',e=>{
    const i=e.target; if(i.tagName!=='IMG')return;
    if(i.dataset.fb&&!i.dataset.failed){i.dataset.failed='1';i.src=i.dataset.fb}else i.classList.add('ld');
  },true);
  const settle=()=>$$('img').forEach(i=>{if(i.complete&&i.naturalWidth)i.classList.add('ld')});
  settle(); setTimeout(()=>$$('img').forEach(i=>i.classList.add('ld')),4500);

  /* ----- ripple + sparkles on touch ----- */
  document.addEventListener('pointerdown',e=>{
    const t=e.target.closest('.btn,.ib,.add,.chip,.cat,.fab,.rn');
    if(t&&!reduce){
      const r=t.getBoundingClientRect(),s=Math.max(r.width,r.height),sp=document.createElement('span');
      sp.className='ripple';sp.style.cssText=`width:${s}px;height:${s}px;left:${e.clientX-r.left-s/2}px;top:${e.clientY-r.top-s/2}px`;
      if(getComputedStyle(t).position==='static')t.style.position='relative';
      t.style.overflow='hidden';t.appendChild(sp);setTimeout(()=>sp.remove(),700);
    }
    if(!reduce&&e.target.closest('.card .cl,.cat,.btn.gold,.hero .btn'))sparkle(e.clientX,e.clientY);
  });
  function sparkle(x,y){
    for(let i=0;i<6;i++){
      const s=document.createElement('i'),a=Math.random()*6.28,d=22+Math.random()*34;
      s.className='spark';s.style.cssText=`left:${x-5}px;top:${y-5}px;--x:${Math.cos(a)*d}px;--y:${Math.sin(a)*d}px`;
      document.body.appendChild(s);setTimeout(()=>s.remove(),900);
    }
  }

  /* ----- scroll reveal ----- */
  const io=new IntersectionObserver(es=>es.forEach(en=>{if(en.isIntersecting){en.target.classList.add('in');io.unobserve(en.target)}}),{threshold:.08,rootMargin:'0px 0px -4% 0px'});
  const watch=(root=document)=>$$('.rv:not(.in)',root).forEach((el,i)=>{el.style.setProperty('--d',(i%4)*0.07+'s');io.observe(el)});
  watch(); window.hubbWatch=watch;

  /* ----- touch / mouse dynamics on cards: 3D tilt, glare that follows the finger, press-in ----- */
  let active=null;
  const tilt=(c,e)=>{
    const r=c.getBoundingClientRect(),x=(e.clientX-r.left)/r.width,y=(e.clientY-r.top)/r.height;
    c.style.setProperty('--ry',((x-.5)*14).toFixed(2)+'deg');
    c.style.setProperty('--rx',((.5-y)*14).toFixed(2)+'deg');
    c.style.setProperty('--mx',(x*100).toFixed(1)+'%');
    c.style.setProperty('--my',(y*100).toFixed(1)+'%');
  };
  const rest=c=>{c.classList.remove('pressed','tilting');['--rx','--ry','--mx','--my'].forEach(k=>c.style.removeProperty(k))};
  document.addEventListener('pointerdown',e=>{
    const c=e.target.closest('.card:not(.more-c)'); if(!c||reduce||e.target.closest('.add,.wish'))return;
    active=c;c.classList.add('pressed','tilting');tilt(c,e);buzz(6);
  });
  document.addEventListener('pointermove',e=>{
    if(reduce)return;
    if(active)tilt(active,e);
    else if(fine){const c=e.target.closest('.card:not(.more-c)');if(c){c.classList.add('tilting');tilt(c,e)}}
  },{passive:true});
  document.addEventListener('pointerleave',e=>{if(e.target.closest&&fine){const c=e.target.closest('.card');if(c)rest(c)}},true);
  ['pointerup','pointercancel'].forEach(t=>document.addEventListener(t,()=>{if(active){rest(active);active=null}}));
  if(fine)document.addEventListener('mouseout',e=>{const c=e.target.closest&&e.target.closest('.card');if(c&&!c.contains(e.relatedTarget))rest(c)});

  /* ----- hero parallax ----- */
  const gems=$$('.gem'), coll=$('.collage');
  if(gems.length&&!reduce){
    const par=(x,y)=>gems.forEach((g,i)=>{const k=(i+1)*14;g.style.translate=`${x*k}px ${y*k}px`});
    addEventListener('pointermove',e=>{par(e.clientX/innerWidth-.5,e.clientY/innerHeight-.5);if(coll){coll.style.setProperty('--px',((e.clientX/innerWidth-.5)*12).toFixed(1)+'px');coll.style.setProperty('--py',((e.clientY/innerHeight-.5)*12).toFixed(1)+'px')}},{passive:true});
    addEventListener('scroll',()=>par(0,scrollY/-300),{passive:true});
  }

  /* ----- header hides while scrolling down, returns on scroll up ----- */
  const top=$('.top'); let ly=scrollY,tick=false;
  addEventListener('scroll',()=>{if(tick)return;tick=true;requestAnimationFrame(()=>{
    const y=scrollY;top.classList.toggle('hide',y>140&&y>ly+4);if(y<ly-4||y<140)top.classList.remove('hide');ly=y;tick=false})},{passive:true});

  /* ----- saved items (wishlist, kept in this phone's browser) ----- */
  const WK='hubbWish';
  const wl=()=>{try{return JSON.parse(localStorage.getItem(WK)||'[]')}catch(e){return[]}};
  const wsave=a=>{try{localStorage.setItem(WK,JSON.stringify(a))}catch(e){}};
  function wsync(){
    const a=wl().map(String);
    $$('[data-wish]').forEach(b=>{const on=a.includes(b.dataset.wish);b.classList.toggle('on',on);b.setAttribute('aria-pressed',on)});
    $$('.wish-badge').forEach(el=>{el.textContent=a.length;el.hidden=!a.length});
  }
  document.addEventListener('click',e=>{
    const b=e.target.closest('[data-wish]'); if(!b)return;
    e.preventDefault();e.stopPropagation();
    const id=b.dataset.wish; let a=wl().map(String);
    const on=!a.includes(id); a=on?[...a,id]:a.filter(x=>x!==id); wsave(a); wsync();
    b.classList.remove('pop');void b.offsetWidth;b.classList.add('pop'); buzz(on?14:6);
    showToast(on?'Saved to your list ♥':'Removed from saved');
    if(!on&&$('#wgrid')){const c=b.closest('.card');if(c){c.classList.add('gone');setTimeout(()=>{c.remove();wrender()},350)}}
  });
  wsync();

  /* wishlist page */
  async function wrender(){
    const g=$('#wgrid'); if(!g)return;
    const a=wl(); $('#wcount').textContent=a.length?a.length+' saved':'';
    $('#wempty').hidden=a.length>0; if(!a.length){g.innerHTML='';return}
    if(g.dataset.ids===a.join(',')&&g.children.length)return;
    try{
      const r=await fetch('/api/products?ids='+a.join(',')); const items=await r.json();
      const order=new Map(a.map((x,i)=>[+x,i])); items.sort((p,q)=>order.get(p.id)-order.get(q.id));
      g.dataset.ids=a.join(',');
      g.innerHTML=items.map(p=>`<article class="card in"><a href="${p.url}" class="cl"><div class="im"><img src="${esc(p.image)}" alt="${esc(p.name)}" loading="lazy" referrerpolicy="no-referrer" data-fb="${esc(p.fallback)}"><span class="glare"></span>${p.stock<=0?'<span class="tag out">Sold out</span>':p.stock<=3?`<span class="tag low">Only ${p.stock} left</span>`:''}</div><div class="info"><div class="cat-n">${esc(p.category)}</div><h3>${esc(p.name)}</h3><div class="price">${money(p.price)}${p.old_price?`<s>${money(p.old_price)}</s>`:''}</div></div></a><button class="wish on" type="button" data-wish="${p.id}" aria-label="Remove" aria-pressed="true"><svg viewBox="0 0 24 24"><path d="M12 20.5s-7.5-4.6-9.2-9.3C1.7 8 3.4 4.8 6.6 4.5c2-.2 3.7.9 5.4 3 1.7-2.1 3.4-3.2 5.4-3 3.2.3 4.9 3.5 3.8 6.7-1.7 4.7-9.2 9.3-9.2 9.3z"/></svg></button><button class="add" data-add="${p.id}" aria-label="Add to cart" ${p.stock<=0?'disabled':''}>+</button></article>`).join('');
      if(!items.length){$('#wempty').hidden=false}
    }catch(e){g.innerHTML='<p class="muted">Could not load your saved items. Check your connection.</p>'}
  }
  wrender();

  /* ----- add to cart (fly to cart) / buy now ----- */
  async function addToCart(id,qty,btn,go){
    try{
      const r=await fetch('/cart/add',{method:'POST',headers:{'Content-Type':'application/json','X-CSRF':csrf},body:JSON.stringify({id,qty})});
      const j=await r.json();
      if(!j.ok){showToast(j.msg||'Could not add',true);buzz([20,40,20]);return}
      buzz(18);
      if(go){curtain.classList.add('close');setTimeout(()=>location.href='/checkout',380);return}
      const img=btn.closest('.card,.pd')?.querySelector('img');
      const mobile=getComputedStyle($('.tabbar')).display!=='none';
      const target=mobile?$('.tabbar a[href="/cart"]'):$('.icons a[href="/cart"]');
      if(img&&target&&!reduce){
        const a=img.getBoundingClientRect(),b=target.getBoundingClientRect(),f=document.createElement('img');
        f.src=img.currentSrc||img.src;f.className='fly';f.style.left=a.left+a.width/2-28+'px';f.style.top=a.top+a.height/2-28+'px';document.body.appendChild(f);
        requestAnimationFrame(()=>{f.style.left=b.left+b.width/2-28+'px';f.style.top=b.top+b.height/2-28+'px';f.style.transform='scale(.2)';f.style.opacity='.4'});
        setTimeout(()=>f.remove(),900);
      }
      if(btn.classList.contains('add')){const t=btn.textContent;btn.textContent='✓';btn.classList.add('done');setTimeout(()=>{btn.textContent=t;btn.classList.remove('done')},1300)}
      setTimeout(()=>{$$('.cart-badge').forEach(el=>{el.textContent=j.count;el.hidden=j.count<1;el.classList.remove('bump');void el.offsetWidth;el.classList.add('bump')});showToast(j.msg)},reduce?0:520);
    }catch(e){showToast('Network error, try again',true)}
  }
  document.addEventListener('click',e=>{
    const b=e.target.closest('[data-add],[data-buy]');
    if(!b)return;e.preventDefault();e.stopPropagation();
    const q=b.dataset.qtyInput?parseInt($(b.dataset.qtyInput).value||1):1;
    addToCart(parseInt(b.dataset.add||b.dataset.buy),q,b,b.hasAttribute('data-buy'));
  });

  /* ----- qty steppers ----- */
  $$('.qty').forEach(w=>{
    const i=$('input',w),max=parseInt(i.max||99);
    $$('button',w).forEach(b=>b.addEventListener('click',()=>{
      let v=parseInt(i.value||1)+(b.dataset.step==='+'?1:-1);i.value=Math.max(1,Math.min(max,v));buzz(5);
      if(w.dataset.auto!==undefined)w.closest('form').submit();
    }));
  });

  /* ----- live search ----- */
  const sov=$('.sov'), sq=$('#sq'), sres=$('#sres'); let st,sseq=0;
  const sopen=()=>{sov.hidden=false;document.body.classList.add('noscroll');requestAnimationFrame(()=>sov.classList.add('open'));setTimeout(()=>sq.focus(),60)};
  const sclose=()=>{sov.classList.remove('open');document.body.classList.remove('noscroll');setTimeout(()=>{sov.hidden=true},250)};
  $$('[data-search]').forEach(b=>b.addEventListener('click',sopen));
  $$('[data-search-close]').forEach(b=>b.addEventListener('click',sclose));
  sov.addEventListener('click',e=>{if(e.target===sov)sclose()});
  addEventListener('keydown',e=>{
    if(e.key==='Escape'&&!sov.hidden)sclose();
    if(e.key==='/'&&sov.hidden&&!/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)){e.preventDefault();sopen()}
  });
  sq.addEventListener('keydown',e=>{if(e.key==='Enter'&&sq.value.trim()){curtain.classList.add('close');setTimeout(()=>location.href='/shop?q='+encodeURIComponent(sq.value.trim()),380)}});
  sq.addEventListener('input',()=>{
    clearTimeout(st); const q=sq.value.trim();
    if(q.length<2){sres.innerHTML='';return}
    st=setTimeout(async()=>{
      const my=++sseq;
      try{
        const r=await fetch('/search.json?q='+encodeURIComponent(q)); const a=await r.json(); if(my!==sseq)return;
        sres.innerHTML=a.length?a.map(p=>`<a class="sr" href="${p.url}"><img src="${esc(p.image)}" alt="" referrerpolicy="no-referrer" data-fb="${esc(p.fallback)}"><span><b>${esc(p.name)}</b><small>${esc(p.category)}${p.stock<=0?' · sold out':''}</small></span><em>${money(p.price)}</em></a>`).join('')+`<a class="sr all" href="/shop?q=${encodeURIComponent(q)}">See all results for “${esc(q)}” →</a>`
          :`<p class="muted" style="padding:14px 4px">Nothing found for “${esc(q)}”. Try “pearl”, “ring” or “bridal”.</p>`;
      }catch(e){sres.innerHTML='<p class="muted" style="padding:14px 4px">Search is not available right now.</p>'}
    },200);
  });

  /* ----- product rails: arrows + drag with mouse ----- */
  $$('.rail').forEach(r=>{
    const sec=r.closest('.rail-s')||document;
    $$('[data-rail]',sec).forEach(b=>b.addEventListener('click',()=>r.scrollBy({left:parseInt(b.dataset.rail)*r.clientWidth*.8,behavior:'smooth'})));
    let down=false,sx=0,sl=0,moved=false;
    r.addEventListener('pointerdown',e=>{if(e.pointerType!=='mouse')return;down=true;moved=false;sx=e.clientX;sl=r.scrollLeft});
    addEventListener('pointermove',e=>{if(!down)return;const dx=e.clientX-sx;if(Math.abs(dx)>4){moved=true;r.classList.add('drag')}r.scrollLeft=sl-dx});
    addEventListener('pointerup',()=>{down=false;setTimeout(()=>r.classList.remove('drag'),0)});
    r.addEventListener('click',e=>{if(moved){e.preventDefault();e.stopPropagation();moved=false}},true);
  });

  /* ----- smooth jump to a section on the same page ----- */
  $$('[data-jump]').forEach(a=>a.addEventListener('click',e=>{
    const t=$(a.getAttribute('href')); if(t){e.preventDefault();t.scrollIntoView({behavior:reduce?'auto':'smooth',block:'start'})}
  }));

  /* ----- product page: tap / hover to zoom, share ----- */
  const z=$('[data-zoom]');
  if(z){
    const move=e=>{const r=z.getBoundingClientRect();z.style.setProperty('--zx',((e.clientX-r.left)/r.width*100)+'%');z.style.setProperty('--zy',((e.clientY-r.top)/r.height*100)+'%')};
    z.addEventListener('click',e=>{if(e.target.closest('.wish'))return;move(e);z.classList.toggle('zoomed');buzz(8)});
    z.addEventListener('pointermove',e=>{if(z.classList.contains('zoomed'))move(e)});
    z.addEventListener('pointerleave',()=>{if(fine)z.classList.remove('zoomed')});
  }
  $$('[data-share]').forEach(b=>b.addEventListener('click',async()=>{
    const d={title:b.dataset.share+' | حب',text:'Look at this on حب jewellery',url:location.href};
    try{if(navigator.share){await navigator.share(d)}else{await navigator.clipboard.writeText(location.href);showToast('Link copied')}}catch(e){}
  }));

  /* ----- Google sign-in ----- */
  window.hubbGoogle=async resp=>{
    try{
      const r=await fetch('/auth/google'+location.search,{method:'POST',headers:{'Content-Type':'application/json','X-CSRF':csrf},body:JSON.stringify({credential:resp.credential})});
      const j=await r.json();
      if(j.ok){curtain.classList.add('close');setTimeout(()=>location.href=j.next,400)}else showToast(j.msg||'Google sign-in failed',true);
    }catch(e){showToast('Google sign-in failed',true)}
  };

  /* ----- order success: auto-open WhatsApp once ----- */
  const wa=$('[data-autowa]');
  if(wa&&!sessionStorage.getItem('wa'+wa.dataset.autowa)){
    sessionStorage.setItem('wa'+wa.dataset.autowa,'1');
    setTimeout(()=>{location.href=wa.href},2200);
  }
})();
