import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const $=id=>document.getElementById(id);
const canvas=document.querySelector('canvas'),renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true});
renderer.setPixelRatio(Math.min(2,devicePixelRatio));
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=T.PCFShadowMap;
const scene=new T.Scene(),camera=new T.OrthographicCamera(-1,1,1,-1,.01,36);
scene.add(new T.HemisphereLight(0xffedff,0xb5a6eb,1.08));
function key(x,y,z,c,strength){
 const l=new T.DirectionalLight(c,strength);l.position.set(x,y,z);l.target.position.set(0,1.3,0);
 scene.add(l,l.target);return l;
}
const sun=key(-3,6,5,0xffdba9,2.25);sun.castShadow=true;
Object.assign(sun.shadow.camera,{top:3.3,bottom:-3.3,left:-3.3,right:3.3,near:.1,far:16});sun.shadow.camera.updateProjectionMatrix();
sun.shadow.mapSize.set(2048,2048);sun.shadow.normalBias=.006;sun.shadow.bias=-.00015;
key(4,3,2,0xa794ff,1.3);key(-1,4,-4,0x9482ff,2);
function lamp(x,y,z,c,strength,distance){
 const light=new T.PointLight(c,strength,distance);light.position.set(x,y,z);scene.add(light);return light;
}
for(const s of [-1,1]){
 lamp(1.7*s,2.05+s*.06,1.22,0xff974a,1.58,2.4);
 lamp(1.05*s,1.53,-.42,0xff8737,.84,1.8);
}
lamp(-.12,1.48,1.24,0xffab41,.49,1.2);
const floor=new T.Mesh(new T.PlaneGeometry(7.5,6),new T.ShaderMaterial({transparent:true,depthWrite:false,
 vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:'varying vec2 v; void main(){vec2 p=max(vec2(0.),abs(v-.5)-vec2(.24,.21));gl_FragColor=vec4(.04,.023,.12,.76*exp(-130.*dot(p,p)));}'}));
floor.rotation.x=-Math.PI/2;floor.position.y=-.165;scene.add(floor);
let aspect,yaw=.33,pitch=.18,zoom=1,drag,paused=false,open=true,mode=0;
const views=[
 [0,1.54,0,.33,.18,2.19,2.77],
 [-.93,1.23,.7,.21,.56,.60,.9],
 [-1.32,2.02,.92,.16,.03,.64,.92],
 [1.65,1.094,.82,.16,.18,.55,.72],
 [0,1.44,.55,.43,.21,2.33,3.01]
];
const focus=new T.Vector3(),target=new T.Vector3(),buttons=[...document.querySelectorAll('nav button')];
let width=1,height=1;
function choose(id){
 mode=id;const [x,y,z,az,el]=views[id];yaw=az;pitch=el;zoom=1;target.set(x,y,z);
 buttons.forEach((b,i)=>b.ariaPressed=String(i===Math.min(3,id===4?0:id)));
}
function resize(){aspect=innerWidth/innerHeight;renderer.setSize(innerWidth,innerHeight,false)}
resize();addEventListener('resize',resize);
canvas.onpointerdown=e=>{drag=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId)};
canvas.onpointermove=e=>{
 if(!drag)return;
 yaw-=(e.clientX-drag[0])*.009;pitch=T.MathUtils.clamp(pitch+(e.clientY-drag[1])*.006,-.17,1.13);
 drag=[e.clientX,e.clientY];
};
canvas.onlostpointercapture=()=>drag=null;
canvas.onwheel=e=>{zoom=T.MathUtils.clamp(zoom*Math.exp(.0009*e.deltaY),.55,1.8)};
canvas.ondblclick=()=>choose(mode);
const loader=new GLTFLoader(),read=id=>loader.parseAsync(Uint8Array.from(atob($(id).textContent),c=>c.charCodeAt(0)).buffer,'');
async function boot(){
 const [stall,merchant,robot]=await Promise.all(['shop','merchant','robot'].map(read));
 const shop=stall.scene,dealer=merchant.scene,pip=robot.scene;
 dealer.position.x=.24;pip.position.set(-.67,0,2.27);pip.rotation.y=-.29;pip.visible=false;
 scene.add(shop,dealer,pip);
 for(const root of [shop,dealer,pip])root.traverse(o=>{
   if(o.isMesh){o.castShadow=o.receiveShadow=true;if(o.isSkinnedMesh)o.frustumCulled=false}
 });
 shop.traverse(o=>{
   if(o.material?.name==='MS_Stock')o.material.roughness=.85;
 });
 const mixers=[merchant,robot].map(asset=>{
   const m=new T.AnimationMixer(asset.scene);m.clipAction(T.AnimationClip.findByName(asset.animations,'Idle')).play();return m
 });
 const lids=['CaseWestLid','CaseEastLid'].map(n=>shop.getObjectByName(n));
 const charms=['Charm1','Charm2','Charm3','Charm4','Charm5','LampWest','LampEast'].map(n=>shop.getObjectByName(n));
 $('lids').onclick=()=>{open=!open;$('lids').textContent=open?'Close cases':'Open cases'};
 $('pip').onclick=()=>{pip.visible=!pip.visible;$('pip').ariaPressed=String(pip.visible);choose(pip.visible?4:0)};
 $('pause').onclick=()=>{paused=!paused;$('pause').textContent=paused?'Play':'Pause'};
 buttons.forEach((b,i)=>b.onclick=()=>{if(i>0){pip.visible=false;$('pip').ariaPressed='false'}choose(i===0&&pip.visible?4:i)});
 $('status').textContent=matchMedia('(pointer:coarse)').matches?'Drag to turn  ·  Double-tap to reset':'Drag to turn  ·  Scroll to zoom';
 choose(0);focus.copy(target);
 let t=0,last=performance.now(),size=3;
 renderer.setAnimationLoop(time=>{
   const dt=Math.max(.001,Math.min(.08,(time-last)/1000));last=time;
   if(!paused){t+=dt;for(const m of mixers)m.update(dt)}
   charms.forEach((o,i)=>o.rotation.z=(i<5?.047:.027)*Math.sin(t*1.67+i*2.15));
   for(const lid of lids)lid.rotation.x=T.MathUtils.damp(lid.rotation.x,T.MathUtils.degToRad(open?lid.userData.open_degrees:lid.userData.closed_degrees),7,dt);
   const v=views[mode],available=Math.max(.38,1-(innerWidth<=720?215:188)/innerHeight);
   const half=zoom*Math.max(v[5]*.975/available,v[6]/aspect);
   size=T.MathUtils.damp(size,half,13,dt);
   height=size;width=size*aspect;
   Object.assign(camera,{top:height,bottom:-height,left:-width,right:width});camera.updateProjectionMatrix();
   focus.lerp(target,1-Math.exp(-13*dt));
   camera.position.setFromSphericalCoords(mode>0&&mode<4?1.64:8,Math.PI/2-pitch,yaw).add(focus);camera.lookAt(focus);
   renderer.render(scene,camera);
 });
}
boot().catch(err=>{$('status').textContent='Unable to load the stall';console.error(err)});
