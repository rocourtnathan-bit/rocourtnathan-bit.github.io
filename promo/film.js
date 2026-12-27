import {T,skClone,W,H,OR,OR2,INK,V,clamp,lerp,ramp,outX,inX,io,outC,inC,spring,pulse,rnd,kf,cv,x,gl,R,S,cam,key,fill,rim,rim2,model,kidsOf,pivot,proj,wpos,text,measure,rise,ring,shock,glow,label,card,OPEN,RELAX,PINCH,mix,makeHand} from './kit.js';
const PI=Math.PI;let env=null,sc=[],shake=0,flash=0,smear=0,ready={};
const voice=t=>env?env[Math.floor(t*60)]??0:0;
// dust
const dust=(()=>{const r=rnd(3),g=new T.BufferGeometry(),a=[];for(let i=0;i<260;i++)a.push((r()-.5)*26,(r()-.5)*14,(r()-.5)*18);g.setAttribute('position',new T.Float32BufferAttribute(a,3));const m=new T.Points(g,new T.PointsMaterial({color:0xffa060,size:.03,transparent:true,opacity:.5}));S.add(m);return m})();
const grp=()=>{const g=new T.Group();g.visible=false;S.add(g);return g};
const look=(p,at=[0,0,0],fov=32,roll=0)=>{cam.fov=fov;cam.position.set(...p);cam.up.set(Math.sin(roll),Math.cos(roll),0);cam.lookAt(...at);cam.updateProjectionMatrix();cam.updateMatrixWorld()};
const lights=(k=2,f=.7,r=6,r2=3,e=1)=>{key.intensity=k;fill.intensity=f;rim.intensity=r;rim2.intensity=r2;S.environmentIntensity=e};
let over=[];const top=f=>over.push(f);   // overlay drawn after GL
const eachMat=(o,f)=>o.traverse(m=>{if(m.isMesh)[].concat(m.material).forEach(f)});
const ownMats=o=>o.traverse(m=>{if(m.isMesh)m.material=Array.isArray(m.material)?m.material.map(q=>q.clone()):m.material.clone()});

// ---- SAM shards
const shards=(()=>{const c=document.createElement('canvas');c.width=1500;c.height=560;const r=rnd(11),tris=[];const nx=16,ny=6,P=[];for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++)P.push([(i+(i%nx?(r()-.5)*.8:0))*1500/nx,(j+(j%ny?(r()-.5)*.8:0))*560/ny]);
 for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const a=P[j*(nx+1)+i],b=P[j*(nx+1)+i+1],d=P[(j+1)*(nx+1)+i],e=P[(j+1)*(nx+1)+i+1];for(const t of r()<.5?[[a,b,d],[b,e,d]]:[[a,b,e],[a,e,d]])tris.push({t,c:[(t[0][0]+t[1][0]+t[2][0])/3,(t[0][1]+t[1][1]+t[2][1])/3],r:[r(),r(),r(),r()]})}
 let done=0;return{draw(p,cx,cy,sc=1,a=1){if(!done){const k=c.getContext('2d');k.font='900 460px Nunito';k.letterSpacing='60px';k.textAlign='center';k.textBaseline='middle';k.fillStyle=OR2;k.fillText('SAM',780,300);done=1}
  if(p<=.0005){x.save();x.globalAlpha=a;x.translate(cx,cy);x.scale(sc,sc);x.drawImage(c,-750,-280);x.restore();return}
  for(const s of tris){const dx=s.c[0]-750,dy=s.c[1]-280,l=Math.hypot(dx,dy)+60,z=1+p*(s.r[0]*3.2-.4),k=p*(900+1500*s.r[1]);const X=cx+(dx+dx/l*k)*sc,Y=cy+(dy+dy/l*k+(s.r[2]-.5)*500*p)*sc;if(z<=.05||X<-400||X>W+400||Y<-400||Y>H+400)continue;
   x.save();x.globalAlpha=a*clamp(1.25-p*.9);x.translate(X,Y);x.rotate(p*(s.r[3]-.5)*9);x.scale(sc*z,sc*z*lerp(1,Math.cos(p*s.r[2]*9),Math.min(1,p*3)));x.beginPath();s.t.forEach((q,i)=>x[i?'lineTo':'moveTo'](q[0]-s.c[0],q[1]-s.c[1]));x.closePath();x.clip();x.drawImage(c,-s.c[0],-s.c[1]);x.restore()}}}})();

const SC={};
// ================= 0-4 HELLO
SC.hello={t:[0,4],draw(t){lights();look([0,0,12]);
 const[X,Y]=kf(t,[[.25,1420,700],[1.05,960,540],[2.35,960,540],[2.75,1420,790],[3.3,1420,790],[3.66,960,850]]);
 glow(960,540,900,.10+.12*voice(t));
 ['S','A','M'].forEach((l,i)=>{const at=2.5+i*.25,p=spring(t-at,1.7,8);if(t<at)return;const xs=[-425,30,478][i];x.save();x.beginPath();x.rect(0,300,W,480);x.clip();const q=io(ramp(t,3.7,3.97));x.translate(960,560);x.scale(1-.09*q,1-.09*q);x.translate(-960,-560);text(l,960+xs,560+430*(1-p),460,{fill:OR2,sp:0});x.restore()});
 top(()=>ring(X,Y,{a:ramp(t,.25,.6),voice:voice(t),pinch:ramp(t,3.74,3.86),r:lerp(44,36,ramp(t,2.3,2.8)),hover:ramp(t,3.4,3.7)}))}};

// ================= 4-12 GPU
const GX={fan_ring_2001:-2.75,fan_holder_2:-3.0,fanB:-2.4,body_RTX_3080_0:-1.55,heatsink_front:-.3,heatsink_back:-.3,heatsink_left:-.3,heatsink_right:-.3,heatpipes:.45,coldplate:.95,motherboard:1.55,cover:2.35,cover_left:2.35,cover_right:2.35,body001:2.35,fanA:3.0,fan_ring_2:3.35,fan_holder:3.6};
const gpu={async load(){const h=await model('rtx3080',4);ownMats(h);const g=grp();const inner=new T.Group();g.add(inner);inner.add(h);h.updateMatrixWorld(true);this.P={};
  const kids=kidsOf(h),arm=kids.find(k=>k.name==='Armature');let fans=[];arm.traverse(o=>{if(o.name==='fan'||o.name==='fan_2')fans.push(o)});
  for(const f of fans){const y=new T.Box3().setFromObject(f).getCenter(V()).y;this.P[y<0?'fanA':'fanB']=pivot(f,inner)}
  for(const k of kids)if(k!==arm)this.P[k.name]=pivot(k,inner);this.g=g;this.i=inner;
  for(const p of Object.values(this.P)){p.userData.m=[];eachMat(p,m=>p.userData.m.push(m))}},
 set(e,spin,focus,fp){for(const[n,p]of Object.entries(this.P)){const hm=p.userData.home;p.position.copy(hm);p.position.x+=(GX[n]??0)*e;if(n==='back_shield')p.position.y+=.45*e;if(n==='12_pin')p.position.z+=.9*e;if(n.startsWith('screw')){p.position.y+=hm.y*.5*e}if(n==='heatsink_front')p.position.y-=.3*e;if(n==='heatsink_back')p.position.y+=.3*e;if(n==='heatsink_left')p.position.z-=.35*e;if(n==='heatsink_right')p.position.z+=.35*e;
   if(n==='fanA')p.rotation.x=spin;if(n==='fanB')p.rotation.x=-spin;
   let dim=0,hot=0;if(focus){hot=focus.a.includes(n)?1-focus.k:0;const h2=focus.b.includes(n)?focus.k:0;hot=(hot+h2)*fp;dim=(1-(focus.a.includes(n)?1-focus.k:0)-h2)*fp}
   for(const m of p.userData.m){m.transparent=dim>.01;m.opacity=1-.88*dim;m.depthWrite=dim<.5;m.emissive.setRGB(1,.36,0);m.emissiveMap=null;m.emissiveIntensity=.3*hot}}}};
SC.gpu={t:[4,12.12],load:()=>gpu.load(),draw(t){lights(1.5,.7,7,5,.8);const g=gpu.g;g.visible=true;
 const inn=spring(t-4,1.3,5.5);const e=t<11?spring(t-6,1.35,5)*(1):1-io(ramp(t,10.95,11.45));const fp=io(ramp(t,8.0,8.35))*(1-io(ramp(t,10.75,11.0))),k=io(ramp(t,9.45,9.75));
 gpu.set(Math.max(0,e),t*9+(t>8?(t-8)*8:0),{a:['fanA','fan_ring_2','fan_holder'],b:['motherboard'],k},fp);
 const[yaw,pit,rol,s]=kf(t,[[4,-2.7,.5,-1.0,.6],[4.7,-1.55,.12,-.42,1.16],[5.85,-1.25,.12,-.3,1.2],[6.35,-.62,.22,0,.96],[8.0,-.45,.2,0,.98],[8.5,-.72,.12,0,1.22],[9.4,-.76,.12,0,1.25],[9.85,-.42,.18,0,1.25],[10.9,-.38,.18,0,1.25],[11.5,-1.35,.1,-.35,1.1],[12.1,-1.5,.1,-.4,1.15]]);
 g.rotation.set(pit,yaw,rol,'ZXY');g.scale.setScalar(s*Math.max(.01,lerp(.25,1,inn)));
 const cx=kf(t,[[8,0],[8.5,-2.7],[9.4,-2.7],[9.85,-2.4],[10.9,-2.4],[11.4,0]])[0];g.position.set(cx,kf(t,[[8,0],[8.5,1.0],[9.4,1.0],[9.85,.1],[11,0]])[0],0);
 const wh=inC(ramp(t,11.75,12.1));g.position.x-=wh*14;smear=wh*160;look([0,.2,11.5]);
 glow(960,540,1000,.22*inn);
 if(t<8){const o=io(ramp(t,5.95,6.4));const z=1+.025*(t-4)/2+o*1.2;x.save();x.translate(960,540);x.scale(z,z);x.translate(-960,-540);x.globalAlpha=(1-o);rise([['TAKE',4.12],['IT',4.37]],385,545,170,t,{sp:.01});rise([['APART',4.62]],1535,545,170,t,{sp:.01,fill:OR2});x.restore()}
 flash=.55*pulse(t,4,9)+.3*pulse(t,6,9);shake=22*pulse(t,4,7)+26*pulse(t,6,7)+14*pulse(t,11.45,10);
 top(()=>{if(t<4.9)shards.draw(outC(ramp(t,3.97,4.9))*1.15,960,560,1);shock(960,540,t,4,1100);shock(960,540,t,6,1000);
  const q=(a)=>ramp(t,a,a+.45)*(1-ramp(t,7.75,7.95));const P=n=>wpos(gpu.P[n]);
  if(t>6.2&&t<8){label(P('fanB').add(V(0,.55,0)),-90,-110,'COOLING FAN 2',q(6.45));label(P('heatsink_front').add(V(0,-.6,0)),-90,170,'HEATSINK',q(6.6));label(P('motherboard').add(V(0,1.1,0)),20,-140,'CIRCUIT BOARD',q(6.75));label(P('back_shield'),-210,30,'I/O BRACKET',q(6.9));label(P('cover').add(V(0,.6,0)),190,-60,'SHROUD',q(7.05));label(P('fanA').add(V(0,.5,0)),110,-190,'COOLING FAN 1',q(7.2))}
  const c1=ramp(t,8.35,8.75)*(1-ramp(t,9.35,9.5)),c2=ramp(t,9.7,10.1)*(1-ramp(t,10.75,10.9));
  card(1180,360,600,'Cooling Fan 1','Spins to pull air through the heatsink fins.',c1);card(1180,400,600,'Circuit Board','Main board connecting the GPU die, memory, and power circuitry.',c2);
  const f=proj(P('fanA')),b=proj(P('motherboard'));const w1=io(ramp(t,7.85,8.2)),w2=io(ramp(t,9.4,9.75));let X=lerp(lerp(1500,f[0],w1),b[0],w2),Y=lerp(lerp(820,f[1],w1),b[1],w2);
  if(t<7.8){[X,Y]=kf(t,[[4.9,1650,900],[5.7,1010,560],[6.1,1010,560],[6.6,1650,960],[7.8,1500,820]])}if(t>10.75){const u=io(ramp(t,10.75,11.05));X=lerp(X,960,u);Y=lerp(Y,540,u)}
  ring(X,Y,{a:ramp(t,4.9,5.2)*(1-ramp(t,11.7,11.85)),voice:voice(t),pinch:ramp(t,5.86,5.97)*(1-ramp(t,6.15,6.35))+ramp(t,10.85,10.95)*(1-ramp(t,11.5,11.65)),hover:ramp(t,8.1,8.3)*(1-ramp(t,10.7,10.8))+ramp(t,5.5,5.7)*(1-ramp(t,6.1,6.3))})})}};

// ================= 12-14 MOTHERBOARD
const ord=['pcb','vrm','chipset','io_panel','branding','chips','caps','connectors'],MBN={pcb:'PCB',connectors:'CONNECTORS',caps:'CAPACITORS',chips:'CHIPS',io_panel:'REAR I/O',chipset:'CHIPSET',vrm:'VRM HEATSINKS',branding:'BRANDING'};
const mbOf=(n,ms)=>{const s=(n+' '+ms.join(' ')).toLowerCase(),a=(...q)=>q.some(k=>s.includes(k));return a('sticker','strixtext','rog_glow','rog_cmos','chip_text','redimage','logo','gibberish','text.')?'branding':a('capacit','capactiro','adio_top')?'caps':a('io_','_io','usb','ethernet','wifi','audio','boardofio','holes')?'io_panel':a('chipset')?'chipset':a('vrm','heatsink')?'vrm':a('chip','transistor','resistor','nuvton','reg modules','sauder','pyramid')?'chips':a('board')?'pcb':'connectors'};
const mb={async load(){const h=await model('motherboard',4);const g=grp();g.add(h);h.updateMatrixWorld(true);this.L={};for(const o of ord){const q=new T.Group();g.add(q);this.L[o]=q}for(const k of kidsOf(h)){const ms=[];eachMat(k,m=>m.name&&ms.push(m.name));this.L[mbOf(k.name,ms)].attach(k)}this.g=g}};
SC.mb={t:[11.9,14],load:()=>mb.load(),draw(t){lights(2.6,1.2,7,4,1.15);mb.g.visible=true;const inn=outX(ramp(t,11.95,12.5));const show=['pcb','connectors','caps','chips','chipset','io_panel','vrm','branding'];
 show.forEach((n,i)=>{const p=spring(t-12.15-i*.07,1.5,7)*(1-inC(ramp(t,13.66,13.95)));mb.L[n].position.y=(i-3.4)*.42*Math.max(0,p)});
 mb.g.position.x=14*(1-inn);smear=(1-inn)*160;mb.g.rotation.set(0,-.5+(t-12)*.42,0);const z=lerp(1.12,1.3,inC(ramp(t,13.5,14)));mb.g.scale.setScalar(z);look([0,3.4,10.5],[0,.05,0],32);glow(960,560,1000,.2);
 rise([['LAYER',12.05],['BY',12.3],['LAYER',12.55]],960,540,215,t,{sp:0,out:12.85});shake=16*pulse(t,12.15,8)+20*pulse(t,13.95,8);
 top(()=>{show.forEach((n,i)=>{const p=ramp(t,12.85+i*.04,13.15+i*.04)*(1-ramp(t,13.6,13.72));if(p<=0)return;const L=i%2;const[,Y]=proj(V(0,mb.L[n].position.y*z,0));const X=L?250:1670,q=outX(p);const e=L?430:1490;x.save();x.globalAlpha=Math.min(1,p*2);x.strokeStyle=OR2;x.lineWidth=2.5;x.beginPath();x.moveTo(e,Y);x.lineTo(e+(L?1:-1)*150*q,Y);x.stroke();x.fillStyle=OR2;x.beginPath();x.arc(e+(L?1:-1)*150*q,Y,6,0,7);x.fill();text(MBN[n],e+(L?-22:22),Y,30,{al:L?'right':'left',sp:.08});x.restore()})})}};

// ================= 14-22 HANDS
const dr={async load(){const h=await model('drone',4.2),g=grp();g.add(h);this.mx=new T.AnimationMixer(h);const c=h.userData.anims.find(a=>a.name==='hover');this.dur=c.duration;this.mx.clipAction(c).play();this.mx.setTime(.5);h.updateMatrixWorld(true);const b=new T.Box3();h.traverse(o=>{if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingBox();b.union(o.boundingBox.clone().applyMatrix4(o.matrixWorld));o.frustumCulled=false}});if(!b.isEmpty())h.position.sub(b.getCenter(V()));this.g=g;hands()}};
let hA,hB;const hands=()=>{if(hA)return;hA=makeHand();hB=makeHand(true);hA.visible=hB.visible=false;S.add(hA,hB)};
SC.hands={t:[14,22],load:()=>dr.load(),draw(t){lights(1.1,.5,8,6,.7);look([0,0,12]);hA.visible=t>14.74;
 const jt=V(Math.sin(t*1.7)*.05,Math.sin(t*2.3)*.06,0);
 if(t<16.02){const up=outX(ramp(t,14.75,15.5)),ex=inC(ramp(t,15.75,16.0));hA.position.set(3.75+ex*3,-7.2+6.0*up-ex*2,0).add(jt);hA.rotation.set(-.15,.35-.5*ramp(t,14.8,16),-.08);hA.scale.setScalar(2.05);
  hA.userData.pose(mix(PINCH,OPEN,spring(t-15.0,1.6,6)));glow(1500,600,760,.26*up);
  rise([['NO',14.12],['MOUSE.',14.3]],150,430,176,t,{al:'left',out:15.75,sp:.0});rise([['JUST',14.98],['YOUR',15.1]],150,615,176,t,{al:'left',out:15.78,sp:.0});rise([['HANDS.',15.24]],150,800,176,t,{al:'left',out:15.8,sp:.0,fill:OR2});
  // strike through MOUSE
  const p=outX(ramp(t,14.72,14.95));if(p>0&&t<15.75){const a=150+measure('NO',176,0)+53,w=measure('MOUSE.',176,0);top(()=>{x.save();x.strokeStyle=OR;x.lineWidth=16;x.lineCap='round';x.beginPath();const q=inX(ramp(t,15.55,15.75));x.beginPath();x.moveTo(a-10+(w+10)*q,440);x.lineTo(a-10+(w+10)*p,440);x.stroke();x.restore()})}
  shake=14*pulse(t,15.0,8);return}
 const d=dr.g;d.visible=true;dr.mx.setTime((t*1)%dr.dur);
 const grab=ramp(t,16.62,16.78)*(1-ramp(t,18.0,18.15));const pal=io(ramp(t,18.0,18.4))*(1-ramp(t,19.85,20.05));
 const path=[[16,4.6,-3.8],[16.6,1.25,-1.0],[16.8,1.2,-.95],[17.25,-1.9,.35],[17.75,1.7,.75],[18.05,.35,-.35]];
 const dn=spring(t-15.95,1.2,5);const[hx,hy]=kf(t,path);
 let dp=V(0,.45,0);if(t>16.78&&t<18.05)dp=V(hx-1.2,hy+.95+.45,0);if(t>=18.05)dp=V(.35-1.2,-.35+1.4,0).lerp(V(0,.75,0),io(ramp(t,18.1,18.5)));
 const turn=kf(t,[[18.4,0],[18.95,-2.4],[19.0,-2.4],[19.75,1.6]])[0];const zoom=io(ramp(t,20.45,21.35)),thru=inC(ramp(t,21.45,21.98));
 d.position.copy(dp).multiplyScalar(1-zoom);d.position.y+=.05*Math.sin(t*3);d.position.z=thru*9.5;const vx=(kf(t+.03,path)[0]-hx)/.03;
 d.rotation.set(.32+.05*Math.sin(t*2),-.6+turn*1.35+(t-20)*.12*(t>20),t>16.78&&t<18.05?clamp(-vx*.05,-.45,.45):0);d.scale.setScalar(Math.max(.01,dn)*lerp(.92,1.75,zoom));
 // hand A
 const palX=turn*-.75;
 if(t<18.05){hA.position.set(hx+.35,hy-2.05,2.2).add(jt);hA.rotation.set(-.25,.15,-.05);hA.scale.setScalar(1.15);hA.userData.pose(mix(mix(RELAX,OPEN,.45),PINCH,grab))}
 else{const q=io(ramp(t,18.05,18.45)),z=io(ramp(t,20.0,20.4));const sp=lerp(1.2,3.9,zoom);hA.position.set(lerp(lerp(.7,palX*-1,q),sp,z),lerp(lerp(-2.4,-2.5,q),-1.6,z),2.2).add(jt);hA.rotation.set(-.2,.1,lerp(-.05,lerp(palX*.12,-.18,z),q));hA.scale.setScalar(1.15);hA.userData.pose(mix(mix(PINCH,RELAX,ramp(t,18,18.15)),OPEN,q));
  if(t>19.9){hB.visible=true;const e=outX(ramp(t,19.95,20.4));hB.position.set(lerp(-6,-sp,e),-1.6,2.2).sub(jt);hB.rotation.set(-.2,-.1,.18);hB.scale.setScalar(1.15);hB.userData.pose(OPEN)}}
 if(thru>0){hA.position.x+=thru*4;hB.position.x-=thru*4}
 glow(960,450,900,.2);
 const cap=(a,b,s0,s1)=>{rise([[a,s0]],960,215,170,t,{out:s1,fill:OR2,sp:.02});rise([[b,s0+.12]],960,-9999,10,t)};
 rise([['PINCH',16.3],['TO',16.42],['GRAB',16.55]],960,190,150,t,{out:17.62,colors:{0:OR2}});rise([['PALM',18.0],['TO',18.12],['TURN',18.25]],960,190,150,t,{out:19.75,colors:{0:OR2}});rise([['TWO',20.0],['HANDS',20.1],['TO',20.2],['ZOOM',20.3]],960,190,150,t,{out:21.4,colors:{0:OR2,1:OR2}});
 shake=10*pulse(t,16.78,9);flash=.5*ramp(t,21.85,22);
 top(()=>{const tp=proj(hA.userData.tip(8));if(t<18.3){const m=hA.userData.tip(4).add(hA.userData.tip(8)).multiplyScalar(.5),q=proj(m);ring(lerp(tp[0],q[0],grab),lerp(tp[1],q[1],grab),{pinch:grab,hover:ramp(t,16.4,16.6),a:1-ramp(t,18.05,18.25),r:26});shock(q[0],q[1],t,16.75,260)}
  if(t>18.25&&t<20){const c=proj(hA.localToWorld(V(0,.6,0)));const a=ramp(t,18.3,18.6)*(1-ramp(t,19.7,19.9));x.save();x.globalAlpha=a*.9;x.strokeStyle=OR2;x.lineWidth=5;x.lineCap='round';for(const s of[-1,1]){const X=c[0]+s*235;x.beginPath();x.moveTo(X,c[1]-22);x.lineTo(X+s*24,c[1]);x.lineTo(X,c[1]+22);x.stroke()}x.restore()}
  if(t>20.2&&thru<.3){const a=proj(hB.localToWorld(V(0,1.0,0))),b=proj(hA.localToWorld(V(0,1.0,0)));x.save();x.globalAlpha=ramp(t,20.25,20.45)*(1-ramp(t,21.4,21.55));x.strokeStyle=OR2;x.lineWidth=4;x.setLineDash([4,16]);x.lineCap='round';x.beginPath();x.moveTo(a[0]+130,a[1]);x.lineTo(b[0]-130,b[1]);x.stroke();x.restore()}})}};

// ================= 22-30 BUILD A PC
const Q=(X,Y,Z)=>new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(X,Y,Z));
const pc={async load(){const g=grp();this.g=g;const cs=await model('pc_case',4);ownMats(cs);g.add(cs);cs.updateMatrixWorld(true);this.fans=[];this.fm=[];eachMat(cs,m=>{if(m.color){const l=m.color.getHSL({}).l;if(l<.03&&!m.transparent)m.color.set(0x1b1a1a);m.roughness=.5}});
  cs.traverse(o=>{if(/^fan(00\d)?$/.test(o.name))this.fans.push(o)});this.fans=this.fans.map(f=>{const p=pivot(f,cs);ownMats(p);eachMat(p,m=>this.fm.push(m));return p});
  this.glass=pivot(kidsOf(cs).find(k=>k.name==='glass'),cs);eachMat(this.glass,m=>{m.opacity=.16;m.color.set(0x332a24)});this.lid=this.glass;
  this.parts=[];const add=async(n,label,sz,q,to,from,at,rot0)=>{const m=await model(n,sz);const w=new T.Group();w.add(m);m.quaternion.copy(q);g.add(w);this.parts.push({w,to:V(...to),from:V(...from),at,label,rot0:rot0||[.6,.8,.3]})};
  // case: glass faces -x, back is -z
  await add('motherboard','MOTHERBOARD',2.25,Q(V(0,0,-1),V(-1,0,0),V(0,1,0)),[.62,.55,-.55],[-3.2,2.5,-3.4],23,[.5,.6,.4]);
  await add('cpu','CPU',.36,Q(V(0,0,1),V(0,1,0),V(-1,0,0)),[.45,.98,-.5],[-3.6,-1.2,-2.6],24);
  await add('ram','RAM',1.05,Q(V(0,0,-1),V(-1,0,0),V(0,1,0)),[.38,.95,.05],[-3.4,2.6,3.2],25,[.9,.5,.4]);
  await add('power_supply','POWER SUPPLY',1.3,Q(V(-1,0,0),V(0,-1,0),V(0,0,1)),[.1,-1.42,-1.05],[-3.8,-2.1,-3.2],26,[.5,1.1,.2]);
  await add('rtx3080','GRAPHICS CARD',2.45,Q(V(0,1,0),V(0,0,-1),V(-1,0,0)),[.1,-.38,-.38],[-3.6,-1.9,2.9],27,[.7,.6,.5]);
  this.led=new T.PointLight(0xff6d00,0,8,1.4);this.led.position.set(-.3,.9,.6);this.led2=new T.PointLight(0xffd0a0,0,8,1.4);this.led2.position.set(-.6,1.6,.5);g.add(this.led,this.led2)},
 set(t){for(const p of this.parts){const e=t>=p.at?1:inC(ramp(t,p.at-.42,p.at)),f=1-e;const pre=p.to.clone().add(V(-2.0,0,0));const a=p.from.clone().add(V(0,.12*Math.sin(t*1.8+p.at),0));const u=io(ramp(t,p.at-.62,p.at-.2));const v=a.lerp(pre,u);const w=inC(ramp(t,p.at-.22,p.at));v.lerp(p.to,w);p.w.position.copy(v);const r=(1-u);p.w.rotation.set(p.rot0[0]*r+r*Math.sin(t+p.at)*.15,p.rot0[1]*r+r*(t-22)*.25,p.rot0[2]*r);p.w.scale.setScalar(outX(ramp(t,22+.1*(p.at-23),22.6+.1*(p.at-23)))*.999+.001)}}};
SC.pc={t:[22,30.02],load:()=>pc.load(),draw(t){const on=t>=28?1:0,b=on*(.75+.25*Math.cos((t-28)*PI*4)*Math.exp(-(t-28)*3));const dk=io(ramp(t,27.45,27.9));const L=on?.42+.1*ramp(t,28,29):1-.93*dk;lights(2.8*L,1.5*L,7*(on?.8:1-.8*dk),4*(on?.8:1-.8*dk),1.35*L);pc.g.visible=true;pc.set(t);const hum=on*(1+.25*Math.max(0,Math.sin((t-28)*2*PI)));
 pc.led.intensity=46*b*hum;pc.led2.intensity=9*b+(1-on)*5*(1-dk);pc.fm.forEach(m=>{m.emissive?.set(0xff6d00);m.emissiveIntensity=on*2.2*b});pc.fans.forEach((f,i)=>f.children[0]&&(f.rotation.z=on*(t-28)*14));
 const gl0=1-io(ramp(t,27.35,27.95));pc.lid.position.copy(pc.lid.userData.home).add(V(-gl0*.6,0,gl0*7));pc.lid.visible=t>27.3;
 const[a,y,r]=kf(t,[[22,-1.05,1.6,13.5],[23,-1.2,1.2,12.6],[27,-1.42,.8,11.4],[27.95,-1.3,.5,10.8],[28.3,-1.15,.9,9.6],[29.6,-.72,1.0,9.2],[30,-.6,1.0,8.6]],p=>p*p*(3-2*p));
 const hits=[23,24,25,26,27,28];shake=hits.reduce((s,h)=>s+(h===28?30:11)*pulse(t,h,9),0);flash=.5*pulse(t,28,7);
 const side=t<28?1:1-io(ramp(t,28,28.6));look([Math.sin(a)*r,y,Math.cos(a)*r],[0,0,0],32);cam.setViewOffset(W,H,-250*side+(1-side)*-330,0,W,H);
 glow(lerp(1290,1210,side),560,1000,.18*(on?1:1-.8*dk)+.35*on*b*hum*.7);
 if(t<28.05)rise([['BUILD',22.15],['A',22.3],['PC',22.42]],100,170,104,t,{al:'left',out:27.4,colors:{2:OR2}});
 rise([['LIGHT',28.05]],90,440,210,t,{al:'left',out:29.7});rise([['IT',28.25],['UP.',28.4]],90,650,210,t,{al:'left',out:29.72,fill:OR2});
 top(()=>{pc.parts.forEach((p,i)=>{const X=116,Y=330+i*104,a=ramp(t,22.4+i*.08,22.8+i*.08)*(1-ramp(t,27.6+i*.03,27.8+i*.03)),d=spring(t-p.at,2,9);if(a<=0)return;x.save();x.globalAlpha=a;x.beginPath();x.arc(X,Y,18,0,7);x.strokeStyle=t>=p.at?OR:'#6b625b';x.lineWidth=4;x.stroke();if(t>=p.at){x.fillStyle=OR;x.beginPath();x.arc(X,Y,18*Math.max(0,d),0,7);x.fill();x.strokeStyle='#000';x.lineWidth=5;x.lineCap='round';x.beginPath();x.moveTo(X-7,Y);x.lineTo(X-2,Y+6);x.lineTo(X+8,Y-6);x.stroke()}text(p.label,X+46,Y+2,44+6*pulse(t,p.at,6),{al:'left',sp:.05,fill:t>=p.at?INK:'#7d746c'});x.restore();
   const c=proj(wpos(p.w));shock(c[0],c[1],t,p.at,330)});
  let i=pc.parts.findIndex(p=>t<p.at+.12);if(i>=0&&t>22.3){const p=pc.parts[i],c=proj(wpos(p.w));const pr=i?proj(wpos(pc.parts[i-1].w)):[1700,900],s=i?p.at-1+.12:22.3,u=io(ramp(t,s,s+.25));ring(lerp(pr[0],c[0],u),lerp(pr[1],c[1],u),{pinch:ramp(t,p.at-.62,p.at-.5)*(1-ramp(t,p.at,p.at+.1)),hover:ramp(t,s+.15,s+.25),a:ramp(t,22.3,22.5),voice:voice(t)})}
  if(t>28){const c=[1290,560];shock(c[0],c[1],t,28,1300)}})}};

// ================= 30-34 SWIPE
const SW=[['airplane','AIRPLANE',5.6,[0,0,0],[.28,-.6]],['skeleton','SKELETON',5.4,[0,-.05,0],[0,.35]],['eye','EYE',3.9,[0,0,0],[-.05,.1]],['dna','DNA',5.6,[0,0,0],[0,0]],['web_shooter','WEB SHOOTER',4.2,[0,0,0],[.3,.5]],['cpu','CPU',3.6,[0,0,0],[-.1,.3]],['drone','DRONE',4.6,[0,.2,0],[.35,-.6]],['motherboard','MOTHERBOARD',4.6,[0,0,0],[.95,.4]]];
const sw={async load(){hands();const g=grp();this.g=g;this.m=[];const ms=await Promise.all(SW.map(s=>model(s[0],s[2])));ms.forEach((m,i)=>{const w=new T.Group();w.add(m);g.add(w);this.m.push(w)})}};
const swX=t=>{let v=0;for(let i=1;i<8;i++)v+=outX(ramp(t,30+i*.5-.06,30+i*.5+.4));return v};
SC.swipe={t:[30,34],load:()=>sw.load(),draw(t){lights(1.15,.5,7,4,.65);look([0,0,13]);sw.g.visible=true;const v=swX(t),vel=(swX(t+.008)-swX(t-.008))/.016;smear=clamp(vel*13,0,120);
 sw.m.forEach((m,i)=>{const s=SW[i],o=i-v;m.visible=Math.abs(o)<1.6;m.position.set(o*11+s[3][0],s[3][1],0);m.rotation.set(s[4][0],(i===2?0:0)+s[4][1]+(i===2?.35*Math.sin(t*5):(t-30-i*.5)*1.1)-o*1.0,0);m.scale.setScalar(i===0?lerp(.3,1,spring(t-30,1.3,6)):1)});
 glow(960,540,1000,.2);SW.forEach((s,i)=>{const o=i-v;if(Math.abs(o)>1.2)return;const n=s[1],px=Math.min(430,1780/(n.length*.72));text(n,960+o*2300,545,px,{sp:.0,fill:OR})});
 const k=((t-30+.12)%.5)/.5,ph=t<30.38?0:Math.floor((t-30+.12)/.5);hA.visible=t<33.95;const u=ph>0?io(ramp(k,0,.42)):1,back=io(ramp(k,.5,1));const hx=lerp(3.9,1.6,u*(1-back));hA.position.set(hx,-4.0+outX(ramp(t,30,30.35))*.95-inC(ramp(t,33.6,33.95))*3,3.2);hA.rotation.set(-.2,.1,lerp(-.32,.2,u*(1-back)));hA.scale.setScalar(.95);hA.userData.pose(OPEN);
 shake=8*[0,1,2,3,4,5,6,7].reduce((s,i)=>s+pulse(t,30+i*.5,12),0);flash=.3*pulse(t,30,9);
 top(()=>{const c=proj(hA.localToWorld(V(0,.7,0)));if(ph>0&&k<.5){x.save();const g=x.createLinearGradient(c[0],0,c[0]+420*(1-back),0);g.addColorStop(0,`rgba(255,109,0,${.35*(1-k*2)})`);g.addColorStop(1,'rgba(255,109,0,0)');x.fillStyle=g;x.fillRect(c[0],c[1]-90,420,180);x.restore()}})}};

// ================= 34-37 WALL (Sam's actual library, 15 models)
const WL=[['rtx3080','GRAPHICS CARD',[.1,-1.0,-.5]],['motherboard','MOTHERBOARD',[.9,.5,0]],['cpu','CPU',[-.1,.4,0]],['ram','RAM STICK',[.1,1.2,0]],['power_supply','POWER SUPPLY',[.5,.7,0]],['pc_case','PC CASE',[.15,2.2,0]],['storage','SSD',[.9,.4,0],n=>n==='Samsung_Evo_860_2'||n==='Samsung_Evo_860_2'],['storage','M.2 DRIVE',[.9,.3,0],n=>n==='Cube_3'],['*','BUILD A PC',[.12,-1.0,0]],['airplane','AIRPLANE',[.35,-.7,0]],['drone','DRONE',[.35,-.6,0]],['skeleton','SKELETON',[0,.3,0]],['eye','EYE',[-.1,.1,0]],['web_shooter','WEB SHOOTER',[.3,.5,0]],['dna','DNA',[0,0,.3]]];
const wall={async load(){await(pc.g?0:pc.load());const g=grp();this.g=g;this.m=[];const tile=new T.Shape(),w=2.3,h=1.95,r=.24;tile.moveTo(-w+r,-h).lineTo(w-r,-h).quadraticCurveTo(w,-h,w,-h+r).lineTo(w,h-r).quadraticCurveTo(w,h,w-r,h).lineTo(-w+r,h).quadraticCurveTo(-w,h,-w,h-r).lineTo(-w,-h+r).quadraticCurveTo(-w,-h,-w+r,-h);const tg=new T.ShapeGeometry(tile);
  await Promise.all(WL.map(async([n,l,ro,f],i)=>{const c=i%5,rw=Math.floor(i/5),q=new T.Group();q.position.set((c-2)*4.85,(1-rw)*4.15,0);let m;if(n==='*'){pc.set(29);pc.lid.visible=true;pc.lid.position.copy(pc.lid.userData.home);const k=skClone(pc.g);k.visible=true;k.traverse(o=>{if(o.isLight)o.intensity=o.color.g<.6?7:3});k.scale.setScalar(.62);m=new T.Group();m.add(k)}else m=await model(n,n==='skeleton'||n==='dna'||n==='rtx3080'?2.6:n==='pc_case'||n==='eye'?2.35:2.9,f);
   m.position.set(0,.36,1.0);const t=new T.Mesh(tg,new T.MeshBasicMaterial({color:0x0c0a09}));q.add(t,m);g.add(q);this.m[i]={q,m,t,ro,l}}))}};
SC.wall={t:[34,37],load:()=>wall.load(),draw(t){lights(1.5,.8,4,3,.8);wall.g.visible=true;const p=outX(ramp(t,33.98,35.6)),ex=inC(ramp(t,36.5,37));const f=wall.m[1].q.position;look([lerp(f.x,0,p),lerp(f.y+.2,-.15,p),lerp(8.6,29,p)+ex*30],[lerp(f.x,0,p),lerp(f.y+.2,-.15,p),0],32,lerp(.12,0,p));
 const hi=Math.floor((t-34.5)*8);wall.m.forEach((k,i)=>{const a=ramp(t,34+Math.hypot(i%5-1,Math.floor(i/5))*.07,34.35+Math.hypot(i%5-1,Math.floor(i/5))*.07);k.m.rotation.set(k.ro[0],k.ro[1]+(i===12?.3*Math.sin(t*3):(t-34)*.35),k.ro[2]);k.q.scale.setScalar(i===1?1:Math.max(.001,spring((a)*.6,1.2,8)*1));const lit=pulse(t,34.5+i*.125,5);k.t.material.color.setRGB(.012+.35*lit,.01+.13*lit,.009+.0*lit)});
 glow(960,540,1200,.12);shake=12*pulse(t,34,8);
 top(()=>{wall.m.forEach((k,i)=>{const c=proj(k.q.position.clone().add(V(0,-1.6,.02))),s=proj(k.q.position.clone().add(V(1,-1.6,.02)));text(k.l,c[0],c[1],.29*(s[0]-c[0]),{sp:.06,a:p*(1-ex)})});
  const a=1-ramp(t,36.5,36.75),b=ramp(t,35.0,35.25);if(b>0){x.save();x.globalAlpha=.62*b*a;x.fillStyle='#000';x.fillRect(0,0,W,H);x.restore();rise([['15',35.05],['MODELS.',35.2]],960,440,230,t,{out:36.45,colors:{0:OR2}});rise([['ONE',35.5],['LIBRARY.',35.65]],960,680,230,t,{out:36.5})}})}};

// ================= 37-42 PRIVATE
SC.priv={t:[37,42],load:async()=>hands(),draw(t){lights(1.6,.6,8,6,.7);look([0,0,12]);const o=outX(ramp(t,37.05,37.7)),c=io(ramp(t,41.45,41.95));const w=lerp(40,1060,o)*(1-c)+60*c,h=lerp(40,600,outX(ramp(t,37.2,37.9)))*(1-c)+60*c,X=960-w/2,Y=lerp(400,540,c)-h/2;
 hA.visible=t<41.5;const up=outX(ramp(t,37.5,38.3));hA.position.set(.1+Math.sin(t*1.5)*.4,lerp(-4.2,-.75,up)-inC(ramp(t,41.1,41.5))*2,0);hA.rotation.set(-.12,.25*Math.sin(t*1.1),.12*Math.sin(t*1.5));hA.scale.setScalar(1.3);hA.userData.pose(mix(OPEN,PINCH,.5-.5*Math.cos(clamp(t-39,0,2)*PI)));
 this.clip=[X,Y,w,h,Math.min(36,w/2)];glow(960,420,900,.16);
 top(()=>{const v=voice(t);x.save();x.beginPath();x.roundRect(X,Y,w,h,Math.min(36,w/2,h/2));x.strokeStyle=OR;x.lineWidth=4;x.shadowColor=OR;x.shadowBlur=30+50*v;x.stroke();x.restore();const a=ramp(t,37.6,38)*(1-ramp(t,41.3,41.5));
  if(a>0){x.save();x.globalAlpha=a;x.strokeStyle='rgba(255,140,66,.4)';x.lineWidth=2;x.beginPath();x.moveTo(X,Y+58);x.lineTo(X+w,Y+58);x.stroke();for(let i=0;i<3;i++){x.fillStyle=i?'#4a3b30':OR;x.beginPath();x.arc(X+34+i*28,Y+30,8,0,7);x.fill()}text('SAM',X+w/2,Y+31,24,{sp:.15,fill:OR2});
   const r=rnd(5),fold=(v,m)=>{v=((v%(2*m))+2*m)%(2*m);return v>m?2*m-v:v};for(let i=0;i<46;i++){const vx=(r()-.5)*760,vy=(r()-.5)*560,s0=38+r()*1.2,s=t-s0;if(s<0)continue;const m=16,px=X+m+fold(w/2-m+vx*s,w-2*m),py=Y+58+m+fold((h-58)/2-m+vy*s,h-58-2*m);const ed=Math.min(px-X,X+w-px,py-Y-58,Y+h-py);x.globalAlpha=a*Math.min(1,s*3);x.fillStyle=ed<34?'#fff':OR2;x.beginPath();x.arc(px,py,ed<34?7:4.5,0,7);x.fill()}x.restore()}
  rise([['RUNS',37.35],['IN',37.5],['YOUR',37.62],['BROWSER.',37.78]],960,850,112,t,{out:38.75});rise([['YOUR',39.0],['CAMERA',39.15],['FEED',39.35]],960,810,96,t,{out:41.2});rise([['NEVER',39.75],['LEAVES',40.0],['THE',40.2],['PAGE.',40.35]],960,930,112,t,{out:41.25,fill:OR2});
  if(c>.9)ring(960,540,{r:30})})}};

// ================= 42-47.5 LOGO
const CR=['3D MODELS (SKETCHFAB, CC BY 4.0, RESTAGED):  RTX 3080 by _surovic_  ·  Motherboard by MUSHROOM_BUILDS  ·  CPU by Igor.Jop  ·  PC case by SzaBa  ·  RAM by Astrien','Power supply by nofurion  ·  Storage by Blue Lantern  ·  Airplane by Dave Love SketchFab  ·  Drone by hartwelkisaka  ·  Skeleton by Diego Luján García','Eye by kand8998  ·  Web shooter by K_LewisCreates  ·  DNA by Hartoto'];
SC.logo={t:[42,48],draw(t){lights();look([0,0,12]);const p=1-outX(ramp(t,41.98,42.75));glow(960,430,1100,.25*ramp(t,42,42.4)+.15*voice(t));flash=.4*pulse(t,42.5,7);shake=20*pulse(t,42.5,8);const f=1-ramp(t,47.3,47.9);x.globalAlpha=1;
 top(()=>{shards.draw(p<.004?0:p*1.1,960,430-0,1,f*Math.min(1,ramp(t,41.98,42.1)));shock(960,430,t,42.5,1100);
  rise([['COME',43.75],['TAKE',43.88],['SOMETHING',44.0],['APART.',44.35]],960,720,74,t,{sp:.06,out:47.2});
  const q=spring(t-44.9,1.6,8)*(1-inX(ramp(t,47.2,47.45)))*(1-.08*ramp(t,45.9,46)*Math.exp(-Math.max(0,t-46)*7)*Math.cos(Math.max(0,t-46)*22));if(t>44.9){x.save();x.translate(960,850);x.scale(q,q);const s='rocourtnathan-bit.github.io',w=measure(s,42,.03)+100;x.shadowColor=OR;x.shadowBlur=40;x.fillStyle=OR;x.beginPath();x.roundRect(-w/2,-45,w,90,45);x.fill();x.shadowBlur=0;text(s,0,3,42,{fill:'#0b0705',sp:.03});x.restore()}
  CR.forEach((s,i)=>text(s,960,962+i*31,20,{w:600,sp:.01,fill:'#a2978e',a:ramp(t,44.2,44.7)*f}));
  const[rx,ry]=kf(t,[[42.8,1640,600],[43.4,1690,560],[44.95,1690,700],[45.6,1322,890]]);ring(rx,ry,{a:ramp(t,42.9,43.1)*f,voice:t<45.6?voice(t):0,r:30,hover:ramp(t,45.4,45.6)*(1-ramp(t,46.2,46.4)),pinch:ramp(t,45.88,45.98)*(1-ramp(t,46.1,46.3))});shock(960,850,t,46,900)})}};

// ---- frame
const sm=document.createElement('canvas');sm.width=480;sm.height=270;const sx=sm.getContext('2d',{willReadFrequently:true});const tmp=document.createElement('canvas');tmp.width=W;tmp.height=H;const tx=tmp.getContext('2d',{willReadFrequently:true});
const noise=(()=>{const c=document.createElement('canvas');c.width=c.height=256;const k=c.getContext('2d'),d=k.createImageData(256,256),r=rnd(9);for(let i=0;i<d.data.length;i+=4){const v=r()*255;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=9}k.putImageData(d,0,0);return c})();
window.need=async(a,b)=>{await document.fonts.load('900 100px Nunito');await document.fonts.load('600 30px Nunito');env=await fetch('env.json').then(r=>r.json()).catch(()=>null);for(const s of Object.values(SC))if(s.load&&s.t[0]<b&&s.t[1]>a&&!s.ok){await s.load();s.ok=1}};
window.seek=t=>{over=[];shake=flash=smear=0;S.children.forEach(o=>{if(o.isGroup)o.visible=false});cam.clearViewOffset();
 x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.globalCompositeOperation='source-over';x.fillStyle='#000';x.fillRect(0,0,W,H);
 dust.rotation.y=t*.03;const act=Object.values(SC).filter(s=>t>=s.t[0]&&t<s.t[1]);const s=act.length>1&&t<12?act[0]:act.at(-1);if(!s)return;
 s.clip=null;s.draw(t);R.render(S,cam);
 const sh=shake>.2?[Math.sin(t*97)*shake,Math.cos(t*83)*shake]:[0,0];
 if(sh[0]||sh[1]){tx.globalCompositeOperation='copy';tx.drawImage(cv,sh[0]*.4,sh[1]*.4);x.fillStyle='#000';x.fillRect(0,0,W,H);x.drawImage(tmp,0,0)}
 x.save();x.translate(...sh);if(s.clip){x.beginPath();x.roundRect(...s.clip);x.clip()}
 if(smear>3){const n=9;x.globalAlpha=1;for(let i=0;i<n;i++){x.globalAlpha=1/(i+1);x.drawImage(gl,(i/(n-1)-.5)*smear,0)}x.globalAlpha=1}else x.drawImage(gl,0,0);
 sx.globalCompositeOperation='copy';sx.filter='brightness(.85) contrast(1.7) blur(7px)';sx.drawImage(gl,0,0,480,270);sx.filter='none';x.globalCompositeOperation='lighter';x.globalAlpha=.4;x.drawImage(sm,0,0,W,H);x.restore();
 x.save();x.translate(...sh);over.forEach(f=>f());x.restore();
 if(flash>.01){x.save();x.globalCompositeOperation='lighter';x.fillStyle=`rgba(255,150,80,${flash})`;x.fillRect(0,0,W,H);x.restore()}
 const n=Math.floor(t*60);x.save();x.globalCompositeOperation='overlay';for(let i=-1;i<W/256;i++)for(let j=-1;j<H/256;j++)x.drawImage(noise,i*256+(n*97%256),j*256+(n*61%256));x.restore();
};
window.dbg={pc,gpu,mb,T,S,cam,look,wall};window.ready=1;
