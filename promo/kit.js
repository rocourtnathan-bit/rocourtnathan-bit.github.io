import * as T from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {clone as skClone} from 'three/examples/jsm/utils/SkeletonUtils.js';
export {T,skClone};
export const W=1920,H=1080,OR='#ff6d00',OR2='#ff8c42',INK='#f4efe9',V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,p)=>a+(b-a)*p,ramp=(t,a,b)=>clamp((t-a)/(b-a));
export const outX=p=>p>=1?1:1-2**(-10*p),inX=p=>p<=0?0:2**(10*p-10),io=p=>p<.5?4*p*p*p:1-(-2*p+2)**3/2,outC=p=>1-(1-p)**3,inC=p=>p*p*p;
export const spring=(t,f=1.9,d=7)=>t<=0?0:1-Math.exp(-d*t)*Math.cos(2*Math.PI*f*t);
export const pulse=(t,at,d=6)=>t<at?0:Math.exp(-d*(t-at));
export const rnd=s=>{let a=s*2654435761>>>0;return()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}};
// keyframes [[t,...vals]] with ease-in-out between
export const kf=(t,K,e=io)=>{if(t<=K[0][0])return K[0].slice(1);for(let i=1;i<K.length;i++)if(t<K[i][0]){const a=K[i-1],b=K[i],p=e(ramp(t,a[0],b[0]));return a.slice(1).map((v,j)=>lerp(v,b[j+1],p))}return K.at(-1).slice(1)};
export const cv=document.getElementById('c'),x=cv.getContext('2d',{willReadFrequently:true});
export const gl=document.createElement('canvas');
export const R=new T.WebGLRenderer({canvas:gl,antialias:true,alpha:true,preserveDrawingBuffer:true});
R.setSize(W,H,false);R.toneMapping=T.ACESFilmicToneMapping;R.setClearColor(0,0);
export const S=new T.Scene(),cam=new T.PerspectiveCamera(32,W/H,.1,200);
S.environment=new T.PMREMGenerator(R).fromScene(new RoomEnvironment(),.04).texture;
export const key=new T.DirectionalLight(0xffffff,2),fill=new T.DirectionalLight(0xffffff,.7),rim=new T.DirectionalLight(0xff6d00,6),rim2=new T.DirectionalLight(0xff8c42,3);
key.position.set(5,8,5);fill.position.set(-5,3,4);rim.position.set(-6,3,-6);rim2.position.set(7,-2,-5);S.add(key,fill,rim,rim2);
const cache={};
export const raw=n=>cache[n]??=new GLTFLoader().loadAsync('/models/'+n+'/scene.gltf');
const soften=o=>o.traverse(m=>{if(!m.isMesh)return;for(const q of [].concat(m.material)){if(q.metalness!==undefined)q.metalness=Math.min(q.metalness,.35);if(q.roughness!==undefined)q.roughness=Math.max(q.roughness,.38);q.emissiveIntensity=Math.min(q.emissiveIntensity??1,.8)}});
export async function model(n,size=4,filter,rot){const g=await raw(n),o=skClone(g.scene);soften(o);const h=new T.Group();h.add(o);
 if(rot)o.rotation.set(...rot);
 let src=o;if(filter){let t=o;while(t.children.length===1&&!t.children[0].isMesh)t=t.children[0];t.children.filter(c=>!filter(c.name)).forEach(c=>t.remove(c))}
 h.updateMatrixWorld(true);const b=new T.Box3().setFromObject(src),z=b.getSize(V()),m=b.getCenter(V()),sc=size/Math.max(z.x,z.y,z.z);
 o.position.sub(m).multiplyScalar(sc);o.scale.multiplyScalar(sc);h.updateMatrixWorld(true);h.userData.anims=g.animations;h.userData.src=o;return h}
export const kidsOf=h=>{let t=h.userData.src;while(t.children.length===1&&!t.children[0].isMesh)t=t.children[0];return [...t.children]};
export const pivot=(obj,parent)=>{obj.updateMatrixWorld(true);const g=new T.Group(),c=parent.worldToLocal(new T.Box3().setFromObject(obj).getCenter(V()));g.position.copy(c);parent.add(g);g.updateMatrixWorld(true);g.attach(obj);g.userData.home=c.clone();g.name=obj.name;return g};
export const proj=v=>{const p=v.clone().project(cam);return[(p.x+1)*W/2,(1-p.y)*H/2,p.z]};
export const wpos=o=>o.getWorldPosition(V());
// ---- 2D
export const font=(px,w=900)=>`${w} ${px}px Nunito`;
export function text(s,X,Y,px,{a=1,fill=INK,stroke,lw=2,sp=.02,al='center',w=900,base='middle'}={}){if(a<=0)return;x.save();x.globalAlpha*=a;x.font=font(px,w);x.letterSpacing=(sp*px).toFixed(2)+'px';x.textAlign=al;x.textBaseline=base;const ox=al==='center'?sp*px/2:0;if(fill){x.fillStyle=fill;x.fillText(s,X+ox,Y)}if(stroke){x.strokeStyle=stroke;x.lineWidth=lw;x.lineJoin='round';x.strokeText(s,X+ox,Y)}x.restore()}
export const measure=(s,px,sp=.02,w=900)=>{x.save();x.font=font(px,w);x.letterSpacing=sp*px+'px';const m=x.measureText(s).width;x.restore();return m};
// words rising out of a mask, one per start time
export function rise(words,X,Y,px,t,{sp=.02,out=1e9,al='center',gap=.3,colors={},fill=INK}={}){const ws=words.map(w=>measure(w[0],px,sp)),g=px*gap,tot=ws.reduce((a,b)=>a+b)+g*(ws.length-1);let cx=al==='center'?X-tot/2:X;
 words.forEach(([w,at],i)=>{const p=outX(ramp(t,at,at+.5)),q=inX(ramp(t,out+i*.03,out+.28+i*.03));if(p>0&&q<1){x.save();x.beginPath();x.rect(cx-20,Y-px*.62,ws[i]+40,px*1.2);x.clip();text(w,cx,Y+px*1.15*(1-p)-px*1.15*q,px,{al:'left',sp,fill:colors[i]??fill});x.restore()}cx+=ws[i]+g})}
export function ring(X,Y,{pinch=0,a=1,hover=0,voice=0,r=30}={}){if(a<=0)return;x.save();x.globalAlpha=a;const R0=r*lerp(lerp(1,1.25,hover),.62,pinch);
 for(let i=0;i<3;i++){const v=voice*(1-i*.25);if(v>.02){x.beginPath();x.arc(X,Y,R0+10+v*(26+i*30),0,7);x.strokeStyle=`rgba(255,140,66,${.5*v/(i+1)})`;x.lineWidth=3-i*.7;x.stroke()}}
 const g=x.createRadialGradient(X,Y,0,X,Y,R0*3.4);g.addColorStop(0,`rgba(255,109,0,${.22+.3*pinch+.2*voice})`);g.addColorStop(1,'rgba(255,109,0,0)');x.fillStyle=g;x.fillRect(X-R0*3.4,Y-R0*3.4,R0*6.8,R0*6.8);
 x.beginPath();x.arc(X,Y,R0,0,7);x.strokeStyle=pinch>.4||hover>.4||voice>.1?OR2:'rgba(255,255,255,.85)';x.lineWidth=lerp(4.5,8,pinch);x.stroke();x.restore()}
export function shock(X,Y,t,at,max=700,col='255,140,66'){const p=ramp(t,at,at+.6);if(p<=0||p>=1)return;x.save();x.beginPath();x.arc(X,Y,max*outX(p),0,7);x.strokeStyle=`rgba(${col},${(1-p)*.8})`;x.lineWidth=14*(1-p)+1;x.stroke();x.restore()}
export function glow(X,Y,r,a,c='255,109,0'){if(a<=0)return;const g=x.createRadialGradient(X,Y,0,X,Y,r);for(let i=0;i<=8;i++){const p=i/8;g.addColorStop(p,`rgba(${c},${a*(1-p)**2.2})`)}x.fillStyle=g;x.fillRect(X-r,Y-r,2*r,2*r)}
export function label(w3,dx,dy,s,p,col=OR2){if(p<=0)return;const[X,Y]=proj(w3);const q=outX(p);x.save();x.strokeStyle=col;x.fillStyle=col;x.lineWidth=2.5;x.globalAlpha=Math.min(1,p*3);x.beginPath();x.arc(X,Y,6,0,7);x.fill();x.beginPath();x.moveTo(X,Y);x.lineTo(X+dx*q,Y+dy*q);x.stroke();if(p>.3){const a=ramp(p,.3,.6);text(s,X+dx,Y+dy+(dy<0?-26:28),30,{a,sp:.08,al:'center'})}x.restore()}
export function card(X,Y,w,title,desc,p,dot='#ff6d00'){if(p<=0)return;const e=outX(p);x.save();x.globalAlpha=Math.min(1,p*2.5);x.translate(X+80*(1-e),Y);const lines=[];x.font=font(34,600);let l='';for(const k of desc.split(' ')){if(x.measureText(l+' '+k).width>w-96&&l){lines.push(l);l=k}else l=l?l+' '+k:k}lines.push(l);const h=142+lines.length*48;
 x.shadowColor='rgba(255,109,0,.45)';x.shadowBlur=50;x.beginPath();x.roundRect(0,0,w,h,30);x.fillStyle='#0d0805';x.fill();x.shadowBlur=0;x.strokeStyle=OR;x.lineWidth=3;x.stroke();x.fillStyle=dot;x.beginPath();x.arc(52,62,11,0,7);x.fill();text(title.toUpperCase(),82,64,38,{al:'left',sp:.05});lines.forEach((s,i)=>text(s,48,124+i*48,34,{al:'left',sp:0,w:600,fill:'#b9b1aa'}));x.restore()}
// ---- hand: 21 landmarks like MediaPipe
const SEG=[[.4,.34,.27],[.44,.27,.21],[.49,.31,.22],[.45,.29,.22],[.35,.22,.18]],BASE=[[-.24,.24,-.02],[-.3,.96,0],[-.07,1.02,0],[.15,.96,0],[.35,.84,0]];
export const OPEN=[.75,.12,.1,.1, -.16,.1,.08,.06, -.03,.06,.06,.05, .1,.08,.08,.06, .26,.12,.1,.08],RELAX=[.62,.35,.25,.2, -.1,.35,.4,.25, -.02,.45,.5,.3, .06,.5,.55,.3, .16,.5,.5,.3];
export function fk(P){const pts=[V()];for(let f=0;f<5;f++){const[s,a,b,c]=P.slice(f*4,f*4+4);let p=V(...BASE[f]);pts.push(p.clone());let ang=0;[a,b,c].forEach((k,i)=>{ang+=k;const d=f?V(0,Math.cos(ang),-Math.sin(ang)).applyAxisAngle(V(0,0,1),-s):V(-Math.sin(s)*Math.cos(ang)+Math.sin(ang)*.55,Math.cos(s)*Math.cos(ang)+Math.sin(ang)*.25,-Math.sin(ang)*.8).normalize();p=p.clone().addScaledVector(d,SEG[f][i]);pts.push(p)})}return pts}
export const PINCH=(()=>{const r=rnd(7);const cost=q=>{const p=fk(q);let c=p[8].distanceTo(p[4].clone().add(V(0,.1,0)))*10;q.forEach((v,i)=>{c+=(v-start[i])**2*.25;if(v<-.3)c+=(v+.3)**2*50});return c};const start=[.5,.5,.35,.3, -.02,.75,.95,.45, -.02,.45,.45,.25, .07,.32,.35,.2, .2,.22,.25,.15];let b=[...start],c=cost(b);for(let i=0;i<9000;i++){const n=[...b];n[Math.floor(r()*8)]+=(r()-.5)*.25;const k=cost(n);if(k<c){c=k;b=n}}return b})();
export const mix=(a,b,p)=>a.map((v,i)=>lerp(v,b[i],p));
export function makeHand(flip=false){const g=new T.Group(),skin=new T.MeshPhysicalMaterial({color:0x120d0a,roughness:.5,metalness:0,clearcoat:.35,clearcoatRoughness:.5,envMapIntensity:.45}),dot=new T.MeshBasicMaterial({color:0xff7a1a,depthTest:false,transparent:true}),bone=new T.MeshBasicMaterial({color:0xffc9a0,depthTest:false,transparent:true,opacity:.55});
 const sph=new T.SphereGeometry(1,20,14),cyl=new T.CylinderGeometry(1,1,1,18,1);const E=[];for(let f=0;f<5;f++){E.push([0,f*4+1,f?.2:.19,.5]);for(let i=1;i<4;i++)E.push([f*4+i,f*4+i+1,.125-.012*i-(f===4?.02:0)+(f===0?.02:0),1])}E.push([5,9,.17,1],[9,13,.17,1],[13,17,.17,1]);
 const M=[];for(const[a,b,r]of E){const c=new T.Mesh(cyl,skin),l=new T.Mesh(cyl,bone);l.renderOrder=5;g.add(c,l);M.push([a,b,r,c,l])}
 const J=[];for(let i=0;i<21;i++){const s=new T.Mesh(sph,skin),d=new T.Mesh(sph,dot);d.renderOrder=6;g.add(s,d);J.push([s,d])}
 const wr=new T.Mesh(cyl,skin);g.add(wr);const up=V(0,1,0);const put=(m,a,b,r)=>{const d=b.clone().sub(a),l=d.length();m.position.copy(a).addScaledVector(d,.5);m.scale.set(r,l,r);m.quaternion.setFromUnitVectors(up,d.normalize())};
 g.userData={skin,dot,bone,pose(P){const p=fk(P);if(flip)p.forEach(v=>v.x*=-1);this.pts=p;for(const[a,b,r,c,l]of M){put(c,p[a],p[b],r);put(l,p[a],p[b],.014)}p.forEach((v,i)=>{const f=Math.ceil(i/4)-1,k=i%4===0?3:i%4-1;const r=i===0?.24:k===0?(f?.17:.19):.125-.012*k-(f===4?.02:0)+(f===0?.02:0);J[i][0].position.copy(v);J[i][0].scale.setScalar(r);J[i][1].position.copy(v);J[i][1].scale.setScalar(.034)});put(wr,V(0,-.75,.1),V(0,.05,0),.23)},tip(i=8){return g.localToWorld(this.pts[i].clone())}};g.userData.pose(OPEN);return g}
