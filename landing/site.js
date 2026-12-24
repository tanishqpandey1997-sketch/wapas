'use strict';
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)],calm=matchMedia('(prefers-reduced-motion: reduce)').matches;
// the main button offers this visitor's own device
const u=navigator.userAgent,os=/iPhone|iPad|iPod/.test(u)||(/Macintosh/.test(u)&&navigator.maxTouchPoints>1)?'ios':/Android/.test(u)?'and':/Mac/.test(u)?'mac':/Windows/.test(u)?'win':'',c=$(`[data-os="${os}"]`),m=$('#main-cta');
if(c){const a=c.querySelector('.pill');m.textContent=a.textContent;m.setAttribute('href',a.getAttribute('href'));os==='mac'||m.removeAttribute('download');c.parentNode.prepend(c)}else{m.textContent='Open Wapas';m.href='app/';m.removeAttribute('download')}
// hero loop
const v=$('#loop'),b=$('.pause');let own=false;const set=()=>{b.classList.toggle('off',v.paused);b.setAttribute('aria-label',v.paused?'Play the animation':'Pause the animation')};
v.addEventListener('play',set);v.addEventListener('pause',set);b.onclick=()=>{own=!v.paused;v.paused?v.play():v.pause()};if(calm)own=true;set();
new IntersectionObserver(([e])=>{if(own)return;e.isIntersecting?v.play().catch(()=>{}):v.pause()},{threshold:.15}).observe(v);
// feature clips play once when seen, and again when pointed at
const once=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting)return;once.unobserve(e.target);const x=e.target;x.src=x.dataset.src;x.playbackRate=x.defaultPlaybackRate=.75;if(!calm)x.play().catch(()=>{})}),{threshold:.6});
$$('.three video').forEach(x=>{once.observe(x);x.parentNode.addEventListener('mouseenter',()=>{if(!calm&&x.src&&(x.ended||x.paused)){x.currentTime=0;x.play().catch(()=>{})}})});
// demo: the real app with a sample shop, watched from here to tick the steps
const f=$('.stage iframe'),st=$('.stage'),li=$$('#steps li'),done=$('.done');let first=null,ok=[0,0,0];
const small=()=>innerWidth<=760,load=()=>{first=null;ok=[0,0,0];tick();f.src=f.dataset.src};
new IntersectionObserver((e,o)=>{if(e[0].isIntersecting){o.disconnect();load()}},{rootMargin:'600px'}).observe(st);
function tick(){const n=ok.indexOf(0);li.forEach((l,i)=>{l.className=ok[i]?'ok':i===n?'on':'';i===n?l.setAttribute('aria-current','step'):l.removeAttribute('aria-current')});done.classList.toggle('show',n<0)}
addEventListener('message',e=>{if(e.origin!==location.origin||e.source!==f.contentWindow||e.data?.wapas!==1)return;const d=e.data;if(!first)return first=d;if(d.draft>first.draft)ok[0]=1;if(d.sent>first.sent)ok[1]=1;if(d.got>first.got){ok=[1,1,1];$('#say').innerHTML='<em>₹'+Math.round(d.got-first.got).toLocaleString('en-IN')+'</em> is back in the shop.'}tick()});
$('#again').onclick=load;
$$('.seg button').forEach(x=>x.onclick=()=>{$$('.seg button').forEach(y=>y.setAttribute('aria-pressed',y===x));st.className='stage '+x.dataset.v});
if('serviceWorker'in navigator)navigator.serviceWorker.getRegistration('/').then(r=>{if(r&&new URL(r.scope).pathname==='/')r.update().catch(()=>{})}).catch(()=>{});
