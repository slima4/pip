import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const get=id=>document.getElementById(id);
const canvas=document.querySelector('canvas'),renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true});
renderer.setPixelRatio(Math.min(2,devicePixelRatio));
const scene=new T.Scene(),camera=new T.OrthographicCamera(-1,1,1,-1,.01,50);
const light=(x,y,z,c,power)=>{let l=new T.DirectionalLight(c,power);l.position.set(x,y,z);scene.add(l)};
scene.add(new T.HemisphereLight(0xffe7ff,0xd18c9a,1.08));
light(-3,4,4,0xffdbac,1.84);light(3,2,1,0xc3bbff,1.5);light(-1,2,-3,0x939aff,3.54);
const floor=new T.Mesh(new T.PlaneGeometry(2.2,1.7),new T.ShaderMaterial({transparent:true,depthWrite:false,
vertexShader:'varying vec2 v; void main(){v=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
fragmentShader:'varying vec2 v; void main(){float r=distance(v,vec2(.5));gl_FragColor=vec4(.02,.012,.08,.92*exp(-16.*r*r));}'}));
floor.rotation.x=-Math.PI/2;floor.position.y=-.006;scene.add(floor);
function resize(){
 const a=innerWidth/innerHeight,half=Math.max(1.43,1.36/a,1.21*innerHeight/Math.max(100,innerHeight-188));
 camera.left=-half*a;camera.right=half*a;camera.top=half;camera.bottom=-half;camera.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight,false);
}
resize();window.addEventListener('resize',resize);
let yaw=.62,turn=.62,pitch=.15,drag,paused=false,action,mixer;
canvas.onpointerdown=e=>{drag=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId)};
canvas.onpointermove=e=>{
 if(!drag)return;
 yaw=turn=turn-(e.clientX-drag[0])*.012;pitch=T.MathUtils.clamp(pitch+(e.clientY-drag[1])*.007,-.28,.9);
 drag=[e.clientX,e.clientY];get('rear').ariaPressed=get('front').ariaPressed='false'};
canvas.onlostpointercapture=()=>drag=null;
for(const id of ['rear','front'])get(id).onclick=()=>{turn=(id==='rear'?Math.PI+.46:.62);pitch=.15;
 yaw=turn+Math.atan2(Math.sin(yaw-turn),Math.cos(yaw-turn));get('rear').ariaPressed=String(id==='rear');get('front').ariaPressed=String(id==='front')};
get('toggle').onclick=()=>{paused=!paused;get('toggle').textContent=paused?'Play':'Pause'};
async function load(){
 const raw=Uint8Array.from(atob(get('data').textContent),c=>c.charCodeAt(0));
 const {scene:model,animations}=await new GLTFLoader().parseAsync(raw.buffer,'');
 scene.add(model);mixer=new T.AnimationMixer(model);
 model.traverse(o=>{if(o.isSkinnedMesh)o.frustumCulled=false});
 const cube=model.getObjectByName('OfferedMemory'),socket=model.getObjectByName('Socket');
 const bounce=new T.PointLight(0xff8e23,.75,1.5);
 socket.add(bounce);bounce.position.set(0,.01,-.24);
 get('cube').onclick=()=>{bounce.visible=cube.visible=!cube.visible;get('cube').ariaPressed=String(cube.visible)};
 /* TEST_HOOK */
 const buttons=[];
 for(const name of ['Idle','Offer','Acknowledge']){
    const b=document.createElement('button'),clip=T.AnimationClip.findByName(animations,name);
    b.textContent=name;buttons.push(b);document.querySelector('nav').append(b);
    b.onclick=()=>{
       const next=mixer.clipAction(clip);
       if(action&&action!==next)action.fadeOut(.16);
       next.reset().setEffectiveWeight(1).play();
       if(action&&action!==next)next.fadeIn(.16);
       action=next;paused=false;get('toggle').textContent='Pause';
       for(const el of buttons)el.ariaPressed=String(el===b);
       get('status').textContent='Drag to rotate  /  '+clip.duration.toFixed(2)+' s';
    }
 }
 buttons[0].click();
 let last=performance.now();
 renderer.setAnimationLoop(time=>{
   const dt=Math.max(0,Math.min(.08,(time-last)/1000));last=time;
   if(!paused)mixer.update(dt);
   yaw=T.MathUtils.damp(yaw,turn,9,dt);
   const target=new T.Vector3(-.09,1.07,.27);
   camera.position.setFromSphericalCoords(5,Math.PI/2-pitch,yaw).add(target);camera.lookAt(target);
   renderer.render(scene,camera);
 });
}
load().catch(e=>{get('status').textContent='Could not load merchant';console.error(e)});
