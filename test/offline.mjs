// node test/offline.mjs <port>: Wapas is installable, and still opens and works with its server switched off
import {launch,sleep} from './browser.mjs';import {spawn} from 'child_process';
const s=spawn('python3',['-m','http.server','5688','--bind','127.0.0.1','-d',new URL('../app',import.meta.url).pathname],{stdio:'ignore'});await sleep(1200);
const b=await launch(+process.argv[2]),q=await b.page(390,844,true),U='http://127.0.0.1:5688/';await q.send('Page.navigate',{url:U});await sleep(2000);console.log('files saved',await q.ev(`navigator.serviceWorker.ready.then(async()=>(await (await caches.open('wapas-3')).keys()).length)`));
const e=await q.send('Page.getInstallabilityErrors');console.log('install problems',JSON.stringify(e.result?.installabilityErrors??e));
s.kill();await sleep(800);console.log('server',await fetch(U).then(()=>'on',()=>'off'));
await q.send('Page.navigate',{url:'about:blank'});await sleep(300);await q.send('Page.navigate',{url:U});await sleep(1800);
console.log('opens offline',await q.ev('document.title'),'| pictures',await q.ev('[...document.images].every(i=>i.naturalWidth>0)'),'|',await q.ev(`(document.querySelector('[data-do=bulk]').click(),document.querySelectorAll('.slip').length)`),'slips',q.errs);b.close();process.exit()
