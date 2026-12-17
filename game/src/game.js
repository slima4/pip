import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {wetDeck} from './wet.js';
import {world} from './world.js';
import {spawn,height,move,cameraBlock} from './street.js';
import * as sound from './sound.js';

const $=q=>document.querySelector(q);
const canvas=$('canvas'),message=$('#message');
const loader=new GLTFLoader(),clamp=T.MathUtils.clamp,damp=T.MathUtils.damp;
const read=id=>loader.parseAsync(Uint8Array.from(atob($(id).textContent),c=>c.charCodeAt(0)).buffer,'');
async function boot(){
 const r=new T.WebGLRenderer({canvas,antialias:false,powerPreference:'high-performance'});
 const scene=new T.Scene(),camera=new T.PerspectiveCamera(54,1,.045,95);
 scene.background=new T.Color(0x5d60ab);
 scene.fog=new T.FogExp2(0x6868c8,.035);
 let reduced=false;
 function resize(){
   const w=canvas.clientWidth,h=canvas.clientHeight,aspect=w/h;
   const scale=Math.min(1,Math.sqrt((reduced?320000:790000)/(w*h)));
   r.setSize(Math.round(w*scale),Math.round(h*scale),false);
   camera.aspect=aspect;camera.fov=aspect<.85?68:54;camera.updateProjectionMatrix();
 }
 resize();addEventListener('resize',resize);
 const [pip,street]=await Promise.all([read('#hero'),read('#market')]);
 const hero=pip.scene;scene.add(hero);hero.updateMatrixWorld(true);
 const city=world(scene,street.scene);
 const reflect=wetDeck(r,scene,camera,street.scene,city.clock);
 const mixer=new T.AnimationMixer(hero);
 const acts=Object.fromEntries(pip.animations.map(a=>[a.name,mixer.clipAction(a)]));
 acts.Walk.timeScale=1.84;acts.Run.timeScale=1.64;acts.Interact.timeScale=1.65;
 let action;
 function animate(name){
   const next=acts[name];if(action===next)return;
   if(action)action.fadeOut(.16);
   next.reset().setEffectiveWeight(1).fadeIn(.16).play();action=next;
 }
 const signal=hero.getObjectByName('Pack'),glow=new T.Sprite(new T.SpriteMaterial({map:city.fade,depthWrite:false,blending:T.AdditiveBlending,color:0xff9a22}));
 glow.scale.set(.36,.36,1);glow.position.copy(signal.worldToLocal(new T.Vector3(0,216,94).multiplyScalar(1.2/506)));signal.add(glow);
 let backpack;
 hero.traverse(m=>{
    if(!m.isSkinnedMesh)return;
    m.frustumCulled=false;
    if(m.material.name==='Pip_Signal')backpack=m.material;
    if(['Pip_Eyes','Pip_Signal'].includes(m.material.name)){
      m.material.emissive.setRGB(1,.36,.15);m.material.color.setRGB(1,.48,.26);
    }
 });
 const shadow=new T.Mesh(new T.PlaneGeometry(1.65,1.05),new T.MeshBasicMaterial({transparent:true,map:city.fade,color:0x100424,depthWrite:false,opacity:1}));
 shadow.rotation.x=-Math.PI/2;shadow.renderOrder=2;scene.add(shadow);
 const touch=matchMedia('(pointer:coarse),(max-width:700px)');
 const p=hero.position,keys=new Set(),stick=new T.Vector2(),velocity=new T.Vector2(),aim=new T.Vector3(),desired=new T.Vector3();
 let yaw,pitch,orbit,face,blendHeight,zoom,step,near,found,win,wait,tip,tipUntil,elapsed=0,lastInput=0,doorAmount;
 function updateHUD(){
   document.querySelectorAll('#counter i').forEach((el,i)=>el.classList.toggle('lit',i<found));
   $('#goal').textContent=win?'Signal restored':found===3?'Return to the brass door':'Find the memory cubes';
 }
 function reset(){
   p.set(spawn.x,0,spawn.z);yaw=face=blendHeight=step=found=wait=tipUntil=doorAmount=0;pitch=.077;
   orbit=4.34;zoom=1;near=-1;win=false;keys.clear();stick.set(0,0);$('#pad i').style.transform='none';velocity.set(0,0);hero.rotation.y=0;
   for(const cube of city.cubes)cube.visible=true;
   if(city.door)city.door.rotation.y=0;
   lastInput=elapsed;updateHUD();animate('Idle');
 }
 function toast(text,len=1.8){tip=text;tipUntil=elapsed+len}
 function audioToggle(){
   sound.toggle();$('#waves').setAttribute('d',sound.muted?'M16 9L22 15M22 9L16 15':'M16 8Q20 12 16 16M19 5Q26 12 19 19');
 }
 function interact(){
   if(!win&&wait>0&&action!==acts.Listen)return;
   if(win){reset();return}
   tipUntil=0;
   if(near>=0){
     const g=city.cubes[near];
     face=Math.atan2(p.x-g.position.x,p.z-g.position.z);
     wait=.8;animate('Interact');found++;g.visible=false;near=-1;
     const hz=[392,494,587][found-1];
     sound.note(hz);sound.note(hz*1.5,.9,.15,.13);
     if(found<3)toast(found===1?'One memory recovered':'One more memory to find',1.25);
     else toast('The door is listening',1.75);
   }else if(Math.hypot(p.x+1,p.z-.6)<1.9){
     if(found===3){
       win=true;wait=1.45;animate('Interact');face=0;
       [392,494,587,784,988].forEach((hz,i)=>sound.note(hz,1.65,.18,i*.22));
     }else toast('The door needs all three memories');
   }else {
     animate('Listen');wait=1.76;sound.note(246,.8,.08);
     const target=city.cubes.filter(g=>g.visible).map(g=>g.position)
       .sort((a,b)=>a.distanceToSquared(p)-b.distanceToSquared(p))[0]??new T.Vector3(-1,1,.5);
     const dx=target.x-p.x,dz=target.z-p.z;
     const dir=Math.atan2(-dx,-dz)-yaw;
     toast((found<3?'Memory':'Door')+'  ·  '+Math.ceil(Math.hypot(dx,dz))+' m '+(Math.cos(dir)<-.64?'behind you':Math.abs(Math.sin(dir))<.38?'ahead':Math.sin(dir)>0?'to your left':'to your right'));
   }
   updateHUD();
 }
 function release(){keys.clear();stick.set(0,0);$('#pad i').style.transform='none';velocity.set(0,0);drag=null}
 addEventListener('keydown',e=>{
   if(e.altKey||e.ctrlKey||e.metaKey)return;
   if(e.code.startsWith('Arrow'))e.preventDefault();
   keys.add(e.code);if(e.repeat)return;
   sound.init();lastInput=elapsed;
   if(e.code==='KeyR')reset();
   if(e.code==='KeyE')interact();
   if(e.code==='KeyM')audioToggle();
   if(e.code==='KeyC'){yaw=face;pitch=.077;zoom=1}
 });
 addEventListener('keyup',e=>keys.delete(e.code));addEventListener('blur',release);
 document.addEventListener('visibilitychange',release);
 window.addEventListener('pointerdown',()=>sound.init());
 $('#restart').onclick=reset;$('#audio').onclick=audioToggle;$('#use').onclick=interact;
 let drag=null;
 canvas.onpointerdown=e=>{drag=e.pointerId;canvas.setPointerCapture(drag)};
 canvas.onpointermove=e=>{
   if(e.pointerId!==drag)return;
   yaw-=e.movementX*.006;pitch=clamp(pitch+e.movementY*.004,-.06,.92);
 };
 canvas.onlostpointercapture=()=>drag=null;
 canvas.onwheel=e=>zoom=clamp(zoom+e.deltaY*.00085,.68,1.33);
 canvas.ondblclick=()=>{yaw=face;pitch=.077;zoom=1};
 const pad=$('#pad');
 function joystick(e){
   const rect=pad.getBoundingClientRect();
   stick.set((e.clientX-rect.x-rect.width*.5)/43,(e.clientY-rect.y-rect.height*.5)/43).clampLength(0,1);
   $('#pad i').style.transform='translate('+stick.x*34+'px,'+stick.y*34+'px)';
 }
 pad.onpointerdown=e=>{pad.setPointerCapture(e.pointerId);joystick(e)};
 pad.onpointermove=e=>{if(pad.hasPointerCapture(e.pointerId))joystick(e)};
 pad.onlostpointercapture=()=>{stick.set(0,0);$('#pad i').style.transform='none'};
 const key=k=>Number(keys.has(k));
 function motion(dt){
   yaw+=(key('ArrowLeft')-key('ArrowRight'))*dt*1.93;
   pitch=clamp(pitch+(key('ArrowDown')-key('ArrowUp'))*dt,-.06,.92);
   let a=key('KeyD')-key('KeyA')+stick.x,b=key('KeyS')-key('KeyW')+stick.y;
   let m=Math.hypot(a,b),running=keys.has('ShiftLeft')||keys.has('ShiftRight')||stick.length()>.83;
   if(m>1){a/=m;b/=m}
   if(m>.13&&action===acts.Listen)wait=0;
   if(m<.13||wait>0||win)a=b=0;
   const speed=running?3.15:1.75;
   const dx=(Math.cos(yaw)*a+Math.sin(yaw)*b)*speed,dz=(Math.cos(yaw)*b-Math.sin(yaw)*a)*speed;
   velocity.x=damp(velocity.x,dx,19,dt);velocity.y=damp(velocity.y,dz,19,dt);
   const x=p.x,z=p.z;
   move(p,velocity.x*dt,velocity.y*dt);p.y=height(p.z);
   const dist=Math.hypot(x-p.x,z-p.z);
   if(a||b)face=Math.atan2(-dx,-dz);
   const angle=face-hero.rotation.y;
   hero.rotation.y+=Math.atan2(Math.sin(angle),Math.cos(angle))*(1-Math.exp(-dt*17));
   if(wait<=0)animate(dist>.09*dt?(running?'Run':'Walk'):'Idle');
   if(dist>0){step+=dist;if(step>(running?.65:.47)){step=0;sound.note(141,.105,.094,0,.41);sound.note(388,.07,.027,.02,.72)}}
   mixer.update(dt);
   shadow.position.set(p.x,p.y+.014,p.z);
   shadow.rotation.x=-Math.PI/2+(p.z<6&&p.z>4?.464:0);
 }
 function follow(dt){
   blendHeight=damp(blendHeight,p.y,13,dt);
   const rise=1.50+blendHeight;
   aim.set(p.x,rise,p.z);
   const dist=zoom*(camera.aspect<.85?4.1:4.34);
   desired.set(Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),Math.cos(yaw)*Math.cos(pitch));
   let limit=dist;
   for(let d=.18;d<dist;d+=.09){
     if(cameraBlock(p.x+desired.x*d,rise+desired.y*d,p.z+desired.z*d)){limit=Math.max(.24,d-.13);break}
   }
   orbit=Math.min(limit,damp(orbit,limit,6.6,dt));
   camera.position.copy(aim).addScaledVector(desired,orbit);
   if(orbit<2){
     const lift=(2-orbit)/2;
     camera.position.y+=lift*.79;
     aim.y-=lift*.57;
     // Keep the lane in view looking out from a wall. Swing over the shoulder.
     if(orbit<1.38){
       const ease=1-orbit/1.38;
       aim.addScaledVector(desired,-ease*.44);
       camera.position.y+=ease*.49;
     }
   }
   camera.lookAt(aim);
   glow.material.opacity=Math.max(0,Math.cos(yaw-hero.rotation.y))*.84;
 }
 function quest(dt){
   wait=Math.max(0,wait-dt);near=-1;
   let best=1.58;
   city.cubes.forEach((g,i)=>{const d=Math.hypot(g.position.x-p.x,g.position.z-p.z);if(g.visible&&d<best){near=i;best=d}});
   const hint=touch.matches?'Tap ▣':'E';
   const next=win?'Signal restored  ·  '+hint+' to replay':elapsed<tipUntil?tip:near>=0?hint+'  ·  Recover memory':
     Math.hypot(p.x+1,p.z-.6)<1.9?hint+'  ·  '+(found===3?'Restore the signal':'Inspect door'):'';
   message.hidden=!next;if(message.textContent!==next)message.textContent=next;
   $('footer').classList.toggle('quiet',elapsed-lastInput>8);
   backpack.emissiveIntensity=near>=0?4.7+Math.sin(elapsed*6)*2:3.2;
   doorAmount=damp(doorAmount,win?1:0,3.8,dt);if(city.door)city.door.rotation.y=doorAmount*1.42;
 }
 reset();$('#load').hidden=true;
 for(let el of document.querySelectorAll('aside,footer,#quest,#touch'))el.hidden=false;
 let last=performance.now(),frameCount=0,frameMs=0;
 // Drop internal resolution on slower GPUs without affecting the HUD or controls.


 function frame(time){
   const ms=time-last;
   const dt=clamp(ms/1000,.0001,.10);last=time;elapsed+=dt;
   if(!reduced&&!document.hidden&&ms>0){
     frameMs+=ms;
     if(++frameCount===24){
       if(frameMs/frameCount>40){
         reduced=true;
         resize();
       }
       frameCount=frameMs=0;
     }
   }
   motion(dt);follow(dt);quest(dt);city.update(elapsed,camera);reflect();r.render(scene,camera);
 }
 r.setAnimationLoop(frame);
}
boot().catch(err=>{$('#load').hidden=false;$('#load').textContent='Unable to start. Please enable WebGL 2.';console.error(err)});
