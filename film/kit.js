// models, materials and helpers for the film
import * as T from './lib/three.module.js';
for(const w of[400,500,600,700])await document.fonts.load(w+' 40px Geist');
export const C=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),L=(a,b,k)=>a+(b-a)*k;
export const P=(t,a,b)=>C((t-a)/(b-a));
export const S=(t,a,b)=>{const x=P(t,a,b);return x*x*x*(x*(x*6-15)+10)};
export const O=(t,a,b)=>1-Math.pow(1-P(t,a,b),4);
export const I=(t,a,b)=>Math.pow(P(t,a,b),3);
export const spring=(t,a,d=.8)=>{const x=(t-a)/d;return x<=0?0:1-Math.exp(-5.5*x)*Math.cos(7*x)};
export const rnd=i=>{const x=Math.sin(i*127.1+3.7)*43758.5453;return x-Math.floor(x)};
const mc={};
export function M(c,r=.35,o={}){const k=c+r+JSON.stringify(o);return mc[k]??=new T.MeshPhysicalMaterial({color:c,roughness:r,clearcoat:o.coat??.3,clearcoatRoughness:.18,metalness:o.metal??0,...(o.x||{})})}
export const GR='#0d8a58',DG='#1b1c1f',WH='#ffffff';
function crease(g,cos=.62){g=g.index?g.toNonIndexed():g;const p=g.attributes.position,n=p.count,F=[],m=new Map(),a=new T.Vector3,b=new T.Vector3,c=new T.Vector3;
 for(let i=0;i<n;i+=3){a.fromBufferAttribute(p,i);b.fromBufferAttribute(p,i+1).sub(a);c.fromBufferAttribute(p,i+2).sub(a);F.push(b.clone().cross(c))}
 const key=i=>[p.getX(i),p.getY(i),p.getZ(i)].map(v=>Math.round(v*2000)).join();
 for(let i=0;i<n;i++){const k=key(i);(m.get(k)||m.set(k,[]).get(k)).push(i/3|0)}
 const N=new Float32Array(n*3),q=new T.Vector3;for(let i=0;i<n;i++){const f=F[i/3|0],fl=f.length()||1;q.set(0,0,0);for(const j of m.get(key(i))){const h=F[j],hl=h.length();if(hl&&f.dot(h)/(fl*hl)>cos)q.add(h)}q.normalize();N.set([q.x,q.y,q.z],i*3)}
 g.setAttribute('normal',new T.BufferAttribute(N,3));return g}
export function rr(w,h,r){const s=new T.Shape(),x=-w/2,y=-h/2;s.moveTo(x+r,y);s.lineTo(x+w-r,y);s.absarc(x+w-r,y+r,r,-Math.PI/2,0);s.lineTo(x+w,y+h-r);s.absarc(x+w-r,y+h-r,r,0,Math.PI/2);s.lineTo(x+r,y+h);s.absarc(x+r,y+h-r,r,Math.PI/2,Math.PI);s.lineTo(x,y+r);s.absarc(x+r,y+r,r,Math.PI,Math.PI*1.5);return s}
export function slab(w,h,t,r,b=.06){const g=new T.ExtrudeGeometry(rr(w-2*b,h-2*b,Math.max(r-b,.02)),{depth:t-2*b,bevelEnabled:true,bevelSize:b,bevelThickness:b,bevelSegments:4,curveSegments:14});g.translate(0,0,b-t/2);return crease(g)}
export function face(w,h,r){const g=new T.ShapeGeometry(rr(w,h,r),16),p=g.attributes.position,u=g.attributes.uv;for(let i=0;i<p.count;i++)u.setXY(i,p.getX(i)/w+.5,p.getY(i)/h+.5);return g}
export const soft=(r,z0,z1,b=.18,n=6)=>[...Array(n+1)].map((_,i)=>[r-b+b*Math.sin(Math.PI/2*i/n),z0+b-b*Math.cos(Math.PI/2*i/n)]).concat([...Array(n+1)].map((_,i)=>[r-b+b*Math.cos(Math.PI/2*i/n),z1-b+b*Math.sin(Math.PI/2*i/n)]));
export const turn=(pts,n=72)=>crease(new T.LatheGeometry([[.001,pts[0][1]],...pts,[.001,pts.at(-1)[1]]].map(([r,z])=>new T.Vector2(Math.max(r,.001),z)),n));
export function merge(list){const P=[],N=[],U=[];for(let[g,m]of list){g=g.index?g.toNonIndexed():g.clone();if(m)g.applyMatrix4(m);P.push(...g.attributes.position.array);N.push(...g.attributes.normal.array);U.push(...(g.attributes.uv?.array||new Float32Array(g.attributes.position.count*2)))}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('normal',new T.Float32BufferAttribute(N,3));g.setAttribute('uv',new T.Float32BufferAttribute(U,2));return g}
export const at=(x=0,y=0,z=0,rx=0,ry=0,rz=0)=>new T.Matrix4().compose(new T.Vector3(x,y,z),new T.Quaternion().setFromEuler(new T.Euler(rx,ry,rz)),new T.Vector3(1,1,1));
export function mesh(g,m,sh=1){const o=new T.Mesh(g,m);o.castShadow=!!sh;o.receiveShadow=true;return o}
export const grp=(...a)=>{const g=new T.Group;g.add(...a.filter(Boolean));return g};
export function cnv(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d'),t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;return{c,x,t,w,h}}
export const F='Geist,"Kohinoor Devanagari","Helvetica Neue",sans-serif';
const cg=(s)=>merge([[slab(s*1.5,s*.5,.08,.05,.02)],[slab(s*.5,s*1.5,.09,.05,.02)]]);
export const cross=(s,c,y,z)=>{const o=mesh(cg(s),M(c,.4,{coat:.2}),0);o.position.set(0,y,z);return o};
// ---- strip
const pg=[],dg=[],lg=[];{const p=turn(soft(.93,.1,.72,.26),40),d=turn([...soft(1.17,.06,.95,.3)],40),l=slab(1.1,.09,.04,.03,.012);for(let i=0;i<4;i++)for(const x of[-1.45,1.45]){const y=3.45-i*2.3;pg.push([p,at(x,y,0,Math.PI/2)]);dg.push([d,at(x,y,0,Math.PI/2)]);lg.push([l,at(x,y,.73)])}}
const PG=merge(pg),DGm=merge(dg),LG=merge(lg),SB=slab(6.3,10,.16,.55,.05);
const clear=new T.MeshPhysicalMaterial({color:'#fff',roughness:.06,clearcoat:1,transparent:true,opacity:.1,envMapIntensity:2.6,depthWrite:false});
export const foil=cnv(945,1500),bump=cnv(945,1500);bump.t.colorSpace=T.NoColorSpace;
export function drawFoil(k=0){const x=foil.x;x.setTransform(1,0,0,1,0,0);x.fillStyle='#dfe2e4';x.fillRect(0,0,945,1500);x.save();x.translate(472,560);x.rotate(-.5);x.font=`500 34px ${F}`;x.fillStyle='#8a9094';for(let j=-16;j<16;j++)for(let i=-3;i<3;i++)x.fillText('Pantoprazole 40 mg',i*400+(j%2)*200,j*78);x.restore();
 x.fillStyle='#eef0f1';x.beginPath();x.roundRect(60,1010,825,420,26);x.fill();x.fillStyle='#17181a';x.font=`500 46px ${F}`;x.fillText('Batch',330,1108);x.fillText('PAN552',560,1108);x.fillRect(330,1146,505,3);
 const m=(a,b)=>Math.round(L(a,b,k));x.fillStyle=`rgb(${m(23,214)},${m(24,44)},${m(26,24)})`;x.font=`700 118px ${F}`;x.fillText('EXP',326,1278);x.fillText('01/27',326,1396);
 x.fillStyle='#17181a';const q=10.5;for(let i=0;i<21;i++)for(let j=0;j<21;j++){const f=(a,b)=>{const u=Math.max(Math.abs(i-a-3),Math.abs(j-b-3));return i>=a-1&&i<=a+7&&j>=b-1&&j<=b+7?(u===3||u<=1?1:0):-1};const z=Math.max(f(0,0),f(14,0),f(0,14));if(z===1||(z<0&&rnd(i*31+j*7)>.52))x.fillRect(94+i*q*.95,1062+j*q*.95,q,q)}
 foil.t.needsUpdate=true}
{const x=bump.x;x.fillStyle='#888';x.fillRect(0,0,945,1500);x.strokeStyle='#666';x.lineWidth=2.4;for(let i=-1500;i<2400;i+=11){x.beginPath();x.moveTo(i,0);x.lineTo(i+900,1500);x.moveTo(i,1500);x.lineTo(i+900,0);x.stroke()}
 for(let i=0;i<4;i++)for(const u of[-1.45,1.45]){const X=(u/6.3+.5)*945,Y=(.5-(3.45-i*2.3)/10)*1500,g=x.createRadialGradient(X,Y,120,X,Y,176);g.addColorStop(0,'rgba(150,150,150,.0)');g.addColorStop(.6,'rgba(235,235,235,.75)');g.addColorStop(1,'rgba(136,136,136,0)');x.fillStyle=g;x.fillRect(X-180,Y-180,360,360)}}
const foilM=new T.MeshPhysicalMaterial({map:foil.t,bumpMap:bump.t,bumpScale:2.2,metalness:.72,roughness:.36,clearcoat:.15}),FG=face(6.24,9.94,.52);
export function strip(body='#dfe2e3',pc=GR){const b=mesh(SB,M(body,.28,{coat:.5})),p=mesh(PG,M(pc,.3,{coat:.6})),l=mesh(LG,M(pc===WH?'#d9e2dd':WH,.5,{coat:0}),0),d=mesh(DGm,clear,0),f=mesh(FG,foilM,0);d.renderOrder=2;f.rotation.y=Math.PI;f.position.z=-.085;return grp(b,p,l,d,f)}
// ---- bottles, tube, cartons
const memo={};const geo=(k,f)=>memo[k]??=f();
export function syrup(){return grp(mesh(geo('s1',()=>turn([...soft(2.5,0,7.1,.5).slice(0,-1),[2.2,7.2],[1.5,7.9],[1.15,8.3],[1.15,9]])),M('#26272b',.1,{coat:1})),mesh(geo('s2',()=>turn(soft(2.54,1.3,5.5,.04))),M(WH,.45,{coat:.1})),mesh(geo('s3',()=>turn(soft(2.56,1.3,2.5,.03))),M(GR,.4)),mesh(geo('s4',()=>turn(soft(1.45,8.7,10.5,.16))),M(WH,.35,{coat:.4})),mesh(geo('s5',()=>merge([...Array(36)].map((_,i)=>[new T.BoxGeometry(.07,1.35,.07),at(Math.cos(i*Math.PI/18)*1.46,9.6,Math.sin(i*Math.PI/18)*1.46,0,-i*Math.PI/18)]))),M('#eceeee',.4),0),cross(.95,GR,4,2.56))}
export function vial(){return grp(mesh(geo('v1',()=>turn([...soft(2.1,0,5.9,.4).slice(0,-1),[1.7,6.1],[1.1,6.7],[1,7.3]])),M('#e6e9ea',.08,{coat:1})),mesh(geo('v2',()=>turn(soft(2.13,1,4.6,.04))),M(WH,.45,{coat:.1})),mesh(geo('v3',()=>turn(soft(2.15,3.6,4.6,.03))),M('#cfd3d5',.4)),mesh(geo('v4',()=>turn(soft(1.4,7.1,7.9,.1))),M('#d8dcda',.25,{metal:.9})),mesh(geo('v5',()=>turn(soft(1.5,7.85,8.7,.2))),M(DG,.35,{coat:.5})),cross(.7,DG,2.3,2.14))}
export function drops(){return grp(mesh(geo('d1',()=>turn([...soft(1.75,0,5.4,.45).slice(0,-1),[1.4,5.6],[1,5.9]])),M(WH,.32,{coat:.5})),mesh(geo('d2',()=>turn(soft(1.78,1.1,4.1,.04))),M(DG,.4)),mesh(geo('d3',()=>turn(soft(1.15,5.8,7,.12))),M(DG,.35,{coat:.5})),mesh(geo('d4',()=>turn([[1,6.9],[.62,7.4],[.4,9],[.28,9.25]])),M(DG,.35,{coat:.5})),cross(.62,WH,2.6,1.79))}
export function carton(w=5,h=8,d=3.2,dark=0,name='Metformin',sub='500 mg'){const k=cnv(500,Math.round(500*h/w)),x=k.x,H=k.h,bg=dark?'#1d1e21':'#fbfbfb',fg=dark?'#fff':'#111';x.fillStyle=bg;x.fillRect(0,0,500,H);x.fillStyle=dark?'#fff':GR;x.fillRect(0,H-120,500,120);x.fillStyle=fg;x.font=`600 64px ${F}`;x.fillText(name,44,130);x.font=`400 44px ${F}`;x.fillText(sub,44,190);x.fillStyle=dark?'#fff':'#c9cdd0';for(let i=0;i<4;i++){x.beginPath();x.arc(80+i*76,H-190,26,0,7);x.fill()}k.t.needsUpdate=true;
 const b=mesh(slab(w,h,d,.12,.05),M(bg,.5,{coat:.15})),f=mesh(face(w-.12,h-.12,.05),new T.MeshPhysicalMaterial({map:k.t,roughness:.5,clearcoat:.15}),0);f.position.z=d/2+.01;const g=grp(b,f);b.position.y=f.position.y=h/2;return g}
export function coin(){const g=turn(soft(1.5,-.16,.16,.07),64),e=geo('ce',()=>merge([...Array(60)].map((_,i)=>[new T.BoxGeometry(.05,.24,.06),at(Math.cos(i*Math.PI/30)*1.5,0,Math.sin(i*Math.PI/30)*1.5,0,-i*Math.PI/30)]))),k=memo.ck??=(()=>{const k=cnv(256,256),x=k.x;x.fillStyle=GR;x.fillRect(0,0,256,256);x.strokeStyle='#8fe0bd';x.lineWidth=5;x.beginPath();x.arc(128,128,104,0,7);x.stroke();x.fillStyle='#fff';x.font=`600 150px ${F}`;x.textAlign='center';x.fillText('₹',128,180);k.t.needsUpdate=true;return k})();
 const m=M(GR,.24,{coat:.8,metal:.35}),fm=memo.cf??=new T.MeshPhysicalMaterial({map:k.t,roughness:.26,metalness:.25,clearcoat:.8}),fg=geo('cg',()=>new T.CircleGeometry(1.42,48));const a=mesh(fg,fm,0),b=mesh(fg,fm,0);a.rotation.x=-Math.PI/2;a.position.y=.165;b.rotation.x=Math.PI/2;b.position.y=-.165;return grp(mesh(g,m),mesh(e,m,0),a,b)}
// ---- arrow ribbon (the logo path), flat in XY, unit = 1 icon unit
export function arrow(col,w=3,depth=.5){const pts=[];const add=(x,y)=>pts.push([x,y]);for(let i=0;i<=12;i++)add(L(15,18,i/12),24);for(let i=1;i<=40;i++){const a=Math.PI/2-Math.PI*i/40;add(18+5*Math.cos(a),19+5*Math.sin(a))}for(let i=1;i<=30;i++)add(L(18,9,i/30),14);
 const len=[0];for(let i=1;i<pts.length;i++)len.push(len[i-1]+Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]));const tot=len.at(-1);
 const pos=s=>{const d=C(s)*tot;let i=1;while(i<pts.length-1&&len[i]<d)i++;const k=C((d-len[i-1])/(len[i]-len[i-1])),a=pts[i-1],b=pts[i];return{x:L(a[0],b[0],k),y:-L(a[1],b[1],k),a:Math.atan2(-(b[1]-a[1]),b[0]-a[0])}};
 const n=90,g=new T.BufferGeometry(),V=[],N=[],X=[];for(let i=0;i<=n;i++){const p=pos(i/n),nx=-Math.sin(p.a),ny=Math.cos(p.a);for(const[s,z,nn]of[[-1,0,[-nx,-ny,0]],[-1,depth,[-nx,-ny,0]],[-1,depth,[0,0,1]],[1,depth,[0,0,1]],[1,depth,[nx,ny,0]],[1,0,[nx,ny,0]]]){V.push(p.x+nx*s*w/2,p.y+ny*s*w/2,z);N.push(...nn)}if(i<n)for(const q of[0,2,4]){const a=i*6+q;X.push(a,a+6,a+1,a+1,a+6,a+7)}}
 g.setAttribute('position',new T.Float32BufferAttribute(V,3));g.setAttribute('normal',new T.Float32BufferAttribute(N,3));g.setIndex(X);
 const m=new T.MeshPhysicalMaterial({color:col,roughness:.6,clearcoat:.06,specularIntensity:.35,side:T.DoubleSide}),r=mesh(g,m);const cap=()=>{const c=mesh(new T.CylinderGeometry(w/2,w/2,depth-.012,48),m);c.rotation.x=Math.PI/2;c.position.z=depth/2;return c};const tail=cap(),tip=cap();
 const arm=s=>{const l=5*Math.SQRT2,q=grp(),b=mesh(new T.BoxGeometry(1,w,depth-.02),m),e=cap(),j=cap();q.add(b,e,j);q.position.set(8,-14,0);q.rotation.z=s*Math.PI/4;q.userData.set=k=>{q.visible=k>.001;b.scale.x=Math.max(k*l,.001);b.position.set(k*l/2,0,depth/2);e.position.x=k*l};return q};const u=arm(1),v=arm(-1);
 const G=grp(r,tail,tip,u,v);G.userData={m,pos,set(k,h){g.setDrawRange(0,Math.floor(k*n)*18);r.visible=k>.01;tail.visible=tip.visible=k>.001;const p0=pos(0),p=pos(k);tail.position.set(p0.x,p0.y,depth/2);tip.position.set(p.x,p.y,depth/2);u.userData.set(h);v.userData.set(h)}};return G}
export{T};
