import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const get=id=>document.getElementById(id);
const canvas=document.querySelector('canvas'),renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true});
renderer.setPixelRatio(Math.min(2,devicePixelRatio));
const scene=new T.Scene(),camera=new T.OrthographicCamera(-1,1,1,-1,.01,50);
const light=(x,y,z,c,power)=>{let l=new T.DirectionalLight(c,power);l.position.set(x,y,z);scene.add(l)};
scene.add(new T.HemisphereLight(0xfff0e2,0xa67b9d,1.52));
light(-3,4,4,0xffdbab,1.92);light(3,3,-4,0xffdfb8,2.13);light(1,2,-1,0x948cff,.85);
const floor=new T.Mesh(new T.PlaneGeometry(1.7,1.15),new T.ShaderMaterial({transparent:true,depthWrite:false,
vertexShader:'varying vec2 v; void main(){v=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
fragmentShader:'varying vec2 v; void main(){float r=distance(v,vec2(.5));gl_FragColor=vec4(.02,.012,.08,.75*exp(-20.*r*r));}'}));
floor.rotation.x=-Math.PI/2;floor.position.y=-.006;scene.add(floor);
function resize(){
 const a=innerWidth/innerHeight,half=Math.max(.88,.77/a,.61*innerHeight/Math.max(100,innerHeight-185));
 camera.left= -half*a;camera.right=half*a;camera.top=half;camera.bottom=-half;camera.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight,false);
}
resize();window.addEventListener('resize',resize);
let yaw=.1,turn=.1,pitch=.12,drag,paused=false,action,mixer;
canvas.onpointerdown=e=>{drag=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId)};
canvas.onpointermove=e=>{if(!drag)return;
 yaw=turn=turn-(e.clientX-drag[0])*.012;pitch=T.MathUtils.clamp(pitch+(e.clientY-drag[1])*.007,-.28,.9);
 drag=[e.clientX,e.clientY];get('rear').ariaPressed=get('front').ariaPressed='false'};
canvas.onlostpointercapture=()=>drag=null;
for(const id of ['rear','front'])get(id).onclick=()=>{turn=(id==='rear'?.1:Math.PI-.13);pitch=.12;
 yaw=turn+Math.atan2(Math.sin(yaw-turn),Math.cos(yaw-turn));get('rear').ariaPressed=String(id==='rear');get('front').ariaPressed=String(id==='front')};
get('toggle').onclick=()=>{paused=!paused;get('toggle').textContent=paused?'Play':'Pause'};
async function load(){
 const raw=Uint8Array.from(atob(get('data').textContent),c=>c.charCodeAt(0));
 const {scene:model,animations}=await new GLTFLoader().parseAsync(raw.buffer,'');
 scene.add(model);mixer=new T.AnimationMixer(model);
 // A small additive halo attached to each moving light instead of full-screen bloom.
 const glowCanvas=document.createElement('canvas');
 glowCanvas.width=glowCanvas.height=128;
 const ctx=glowCanvas.getContext('2d'),g=ctx.createRadialGradient(64,64,0,64,64,64);
 g.addColorStop(0,'rgba(255,185,55,.63)');g.addColorStop(.33,'rgba(255,139,17,.43)');
 g.addColorStop(.62,'rgba(255,110,8,.13)');g.addColorStop(1,'rgba(255,73,4,0)');
 ctx.fillStyle=g;ctx.fillRect(0,0,128,128);
 const tex=new T.CanvasTexture(glowCanvas);tex.colorSpace=T.SRGBColorSpace;
 const lights=[];
 function glow(parent,x,y,z,width,side){
   const sprite=new T.Sprite(new T.SpriteMaterial({map:tex,transparent:true,blending:T.AdditiveBlending,depthWrite:false}));
   sprite.scale.set(width,width,1);model.getObjectByName(parent).add(sprite);
   sprite.position.set(x,y,z);lights.push({sprite,side,base:sprite.position.clone()});
 }
 model.updateMatrixWorld(true);
 function haloAt(bone,xyz,w,side){
    const p=model.getObjectByName(bone).worldToLocal(new T.Vector3(...xyz).multiplyScalar(1.2/506));
    glow(bone,p.x,p.y,p.z,w,side);
 }
 haloAt('Pack',[0,216,94],.32,1);
 haloAt('Aerial',[-129,489,-12],.235,0);
 for(const sign of [-1,1])haloAt(sign<0?'EyeL':'EyeR',[sign*32,344,-92],.195,-1);
 model.traverse(o=>{
    if(o.isSkinnedMesh&&['Pip_Signal','Pip_Eyes'].includes(o.material.name)){
       o.material.emissive.setRGB(1,.50,.25);o.material.color.setRGB(1,.49,.30);
    }
 });
 /* TEST_HOOK */
 const buttons=[];
 for(const name of ['Idle','Walk','Run','Listen','Interact']){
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
   const target=new T.Vector3(-.14,.59,0);
   camera.position.setFromSphericalCoords(4,Math.PI/2-pitch,yaw).add(target);camera.lookAt(target);
   for(const {sprite,side,base} of lights){
      sprite.material.opacity=side?Math.max(0,Math.cos(yaw)*side):.62;
      if(!side){
        const parent=sprite.parent;
        const tip=parent.localToWorld(base.clone());
        tip.addScaledVector(camera.position.clone().sub(tip).normalize(),.077);
        sprite.position.copy(parent.worldToLocal(tip));
      }
   }
   renderer.render(scene,camera);
 });
}
load().catch(e=>{get('status').textContent='Could not load Pip';console.error(e)});
