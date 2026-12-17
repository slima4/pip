import * as T from 'three';
import {stalls,memories,blocks} from './street.js';
const {sin,cos,PI}=Math,TAU=PI*2;
let seed=405;
function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
const pick=arr=>arr[Math.floor(rand()*arr.length)];
export function world(scene,market){
 scene.add(market);
 const clock={value:0},pools=[],glints=[],moving=[],batches=new Map(),tmp=new T.Object3D();
 const windowPane=new T.PlaneGeometry(),boxGeo=new T.BoxGeometry(),cylGeo=new T.CylinderGeometry(.5,.5,1,12);
 const lamp=0xffac41,hot=0xffe491,red=0xe53a1a,dark=0x241d37,iron=0x463659,gold=0xb06937;
 const axes=new T.Vector3(0,1,0);
 function inst(geo,x,y,z,w,h,d,c,lit=false,rx=0,ry=0,rz=0){
   const key=geo.uuid+lit;
   if(!batches.has(key))batches.set(key,{geo,lit,matrices:[],colors:[]});
   const group=batches.get(key);
   tmp.position.set(x,y,z);tmp.scale.set(w,h,d);
   if(rx.isQuaternion)tmp.quaternion.copy(rx);else tmp.rotation.set(rx,ry,rz);
   tmp.updateMatrix();group.matrices.push(tmp.matrix.clone());group.colors.push(new T.Color(c));
 }
 const box=(...args)=>inst(boxGeo,...args),cyl=(...args)=>inst(cylGeo,...args);
 function beam(a,b,w,col,lit=false,geo=cylGeo){
   const start=new T.Vector3(...a),end=new T.Vector3(...b),dir=end.clone().sub(start),mid=start.lerp(end,.5);
   inst(geo,...mid.toArray(),w,dir.length()+.01,w,col,lit,new T.Quaternion().setFromUnitVectors(axes,dir.normalize()));
 }
 function line(a,b,drop,col,w,segments=12){
   const pt=t=>[a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])-drop*4*t*(1-t),a[2]+t*(b[2]-a[2])];
   for(let i=0;i<segments;i++)beam(pt(i/segments),pt((i+1)/segments),w,col,false,boxGeo);
   return pt;
 }
 function point(x,y,z,c,p,dist){
   const light=new T.PointLight(c,p,dist,1.65);light.position.set(x,y,z);scene.add(light);return light;
 }
 function flare(x,y,z,size,color=0xff7623,power=.57){
   glints.push([x,y,z,size,new T.Color(color).multiplyScalar(power)]);
 }
 function pool(x,z,r,col,brightness=1){
   pools.push([x,z,r,new T.Color(col).multiplyScalar(brightness)]);
 }
 const sun=new T.DirectionalLight(0xffdbbf,1.74);sun.position.set(-5,9,6);scene.add(sun);
 const rim=new T.DirectionalLight(0x717fff,1.35);rim.position.set(1,3,-7);scene.add(rim);
 scene.add(new T.HemisphereLight(0xffe0f9,0x9284fc,1.1));
 const parts={};
 market.traverse(o=>{
   if(o.userData.kit_id)parts[o.userData.kit_id]=o;
   if(o.isMesh){
     const m=o.material;
     if(m.name.includes('Ember')){m.emissive.setRGB(1,.51,.13);m.color.setRGB(1,.45,.1)}
     if(m.name.includes('Rain')){m.roughness=.59;m.metalness=.22}
     if(m.name.includes('Brass'))m.metalness=.32;
   }
 });
 const fan=market.getObjectByName('LE_Fan_Rotor001')||market.children.find(k=>k.userData.kit_id==='Wall_Fan')?.children.find(n=>n.name.includes('Rotor'));
 const door=parts.Wall_Door.children.find(o=>o.name.includes('Hinge'));
 moving.push(t=>{if(fan)fan.rotation.z=t*.95});
 // Extend the Blender deck with linked copies and batch the identical static meshes.
 const clones=[];
 function copy(kind,x,y,z,ry=0,scale=1){
   const c=parts[kind].clone();c.rotation.set(0,ry,0);c.position.set(x,y,z);c.scale.set(scale,1,1);c.updateMatrixWorld(true);clones.push(c);
 }
 for(let z=10;z<22;z+=2)for(let x=-4;x<2;x+=2)copy('Deck',x,0,z);
 function post(x,z){
   copy('Post',x,0,z);
   flare(x,1.03,z,.93,0xff963b,.52);pool(x,z,1.08,0xff791c,.46);
 }
 for(const x of [-3.88,1.88]){
   for(let z=10;z<=22;z+=2){
     post(x,z-.12);if(z<22)copy('Span',x,0,z-.12,-PI/2);
   }
 }
 for(let i=0;i<3;i++){
   const x=-3.88+i*1.92;copy('Span',x,0,21.88,0,.961);
   if(i)post(x,21.88);
 }
 copy('Span',-3.88,0,9.88);copy('Span',-.12,0,9.88);
 const geom=new Map();
 for(const c of clones)c.traverse(o=>{
   if(o.isMesh){if(!geom.has(o.geometry))geom.set(o.geometry,[]);geom.get(o.geometry).push(o)}
 });
 for(const [g,list] of geom){
   const mesh=new T.InstancedMesh(g,list[0].material,list.length);
   list.forEach((v,i)=>mesh.setMatrixAt(i,v.matrixWorld));scene.add(mesh);
 }
 market.children.filter(o=>o.userData.kit_id==='Post').forEach(o=>{
   const {x,y,z}=o.position;flare(x,y+1.03,z,.87);pool(x,z,1,0xff852f,.52)
 });
 // Layered city. The ring above the gate is visible from the full approach.
 function tower(x,z,w,h,bg=false){
   const base=pick([0x242044,0x302444,0x29284b,0x443050,0x332640]);
   const low=-16;
   box(x,(h+low)/2,z,w,h-low,w,base);
   for(let j=h-.4;j> -9;j-=1.7){
     box(x,j,z,w+.32,.16,w+.32,dark);
     if(rand()<.35)box(x,j+.12,z,w+.28,.08,w+.28,iron);
     for(const side of [-1,1]){
       for(let i=0;i<Math.floor(w/1.05);i++){
         if(rand()<.35)continue;
         const q=(i+.5)*w/Math.floor(w/1.05)-w*.5;
         const color=pick([0xff985b,0xffc874,0xf57563,0xbd74aa,0x665695]);
         inst(windowPane,x+q,j-.7,z+side*(w*.5+.02),.51,.59,1,color,true,0,side===1?0:PI);
         if(rand()>.26)inst(windowPane,x+side*(w*.5+.02),j-.7,z+q,.52,.56,1,color,true,0,side*PI/2);
       }
     }
   }
   for(let i=0;i<3;i++){
     const px=x+(rand()-.5)*w*.77,pz=z+(rand()-.5)*w*.77,L=1+rand()*2.6;
     box(px,h+.39,pz,.73,.78,.85,iron);cyl(px,h+.45+L*.5,pz,.13,L,.13,dark);
     box(px,h+.5+L,pz,.13,.19,.13,0xff4751,true);
   }
   if(!bg){
     const s=x<-1?1:-1;
     for(let k=0;k<2;k++){
       const px=x+s*(w/2+.24),pz=z+w*.32-k*.82;
       cyl(px,(h-12)/2,pz,.59,h+12,.59,0x433052);
       for(let u=h-1;u>-11;u-=3)cyl(px,u,pz,.73,.23,.73,0x78504e);
     }
   }
 }
 for(let i=0;i<32;i++){
   const t=i*TAU/32,r=27+rand()*13;
   tower(-1+r*cos(t),10+r*sin(t),4+rand()*4,5+rand()*19,true)
 }
 for(const side of [-1,1])for(let i=-2;i<5;i++){
   const z=i*6.8+1.35;
   tower(-1+side*(9.6+rand()*6.7),z,4+rand()*2.8,3+rand()*12);
 }
 function exchange(x,z){
   cyl(x,0,z,6,24,6,0x3c2b54, false);
   for(let j=-4;j<=12;j+=1.55){
     cyl(x,j,z,6.42,.25,6.42,dark);
     for(let i=0;i<24;i++){
       let a=i*TAU/24;
       if(rand()>.24)box(x+3.01*sin(a),j-.68,z+3.01*cos(a),.38,.67,.085,pick([lamp,red,0x915285]),true,0,a);
     }
   }
   for(const [y,w,h,c,glow] of [[11,10,.48,dark],[11.3,10.2,.19,0xff9239,true],[11.7,10,.64,iron],[12.15,10.3,.24,dark],[12.5,4,.9,iron],[13,3.3,.23,lamp,true],[13.2,3.6,.24,dark]])cyl(x,y,z,w,h,w,c,glow);
   for(let i=0;i<32;i++){
     let a=i*TAU/32;
     box(x+4.94*sin(a),11.75,z+4.94*cos(a),.62,.29,.12,0xffc780,true,0,a);
     if(i%4===0){
       beam([x+2.9*sin(a),8.9,z+2.9*cos(a)],[x+4.7*sin(a),11,z+4.7*cos(a)],.24,iron);
       cyl(x+4.6*sin(a),12.8,z+4.6*cos(a),.12,1.35,.12,dark);
       box(x+4.6*sin(a),13.5,z+4.6*cos(a),.13,.14,.13,red,true);
     }
   }
   cyl(x,14.4,z,.15,3,.15,dark);box(x,15.94,z,.21,.23,.21,0xff510d,true);
 }
 exchange(-6,-11);exchange(8,33);
 for(let i=0;i<10;i++){
   const z=i<6?-5-i*4:26+(i-6)*4,y=-6+rand()*13;
   box(0,y,z,35,.44,1.4,dark);
   for(let j=-15;j<=15;j+=2.5)box(j,y+.35,z,.29,.19,1.48,lamp,true);
   line([-19,y+3,z],[18,y+4,z],3,dark,.075)
 }
 function lantern(x,y,z,r,type=0){
   const palette=[[0xff7526,0xffab35,0xffda73],[0xd82a18,0xfa4620,0xff7134],[0xff9627,0xffd073,0xffef99]][type];
   box(x,y,z,r,1.08*r,r,palette[1],true);
   for(const s of [-1,1]){
     box(x,y+s*r*.47,z,r*1.013,r*.17,r*1.013,palette[0],true);
     box(x,y+s*r*.62,z,r*.73,r*.13,r*.73,0x52233b);
     box(x,y+s*r*.235,z,r*1.016,r*.032,r*1.016,palette[0],true);
   }
   box(x,y-r*.12,z,r*1.017,r*.18,r*1.017,palette[2],true);
   box(x,y-r*.715,z,.32*r,.087*r,.32*r,gold);
   flare(x,y,z,5.8*r,palette[1],.79)
 }
 function string(a,b,drop,n,w){
   const along=line(a,b,drop,0x221b32,.022);
   for(let i=0;i<n;i++){
     const [x,y,z]=along((i+.5)/n),h=.14+rand()*.16;
     box(x,y-h/2,z,.028,h,.028,dark);
     lantern(x,y-h-w*.65,z,w,[1,0,2,0][i%4]);
   }
 }
 string([-6,5.75,16],[4.4,5.3,18.3],1.14,9,.37);
 string([-6,5.15,10.4],[4.3,5.2,12.4],1.04,9,.29);
 string([-8,8.5,6],[7,8.4,6.4],.64,9,.23);
 string([-5,4.4,2],[5,5.3,1.3],.83,10,.28);
 string([-5,5.2,21.6],[5,5.6,22],1.31,9,.44);
 for(let i=0;i<6;i++)line([-14,8+rand()*5,i*6-7],[12,9+rand()*6,i*5-7],1.7+rand()*2,dark,.035);
 // Graphical nested-square memory motif.
 function stock(x,y,z,size,s){
   box(x,y,z,size,size,size,0xdf610a,true);
   const v=x-s*size*.51;
   box(v,y,z,.012,size*.78,size*.78,0xffbb48,true);
   box(v-s*.009,y,z,.014,size*.61,size*.61,0xfb7710,true);
   box(v-s*.02,y,z,.014,size*.22,size*.22,hot,true);
   box(x,y,z+size*.51,size*.75,size*.75,.01,0xffba57,true);
   box(x,y,z+size*.54,size*.57,size*.57,.012,0xf67c10,true);
 }
 function crate(x,y,z,size){
   box(x,y+size*.5,z,size,size,size,0x75423b);
   for(let a of [-1,1]){
     box(x,y+size*.5,z+a*.41*size,size*1.06,size*1.02,.08,0x48293a);
     box(x+a*.35*size,y+size*.5,z,.052,size*1.1,size*1.08,gold);
   }
   box(x,y+size*.5,z+.509*size,.25*size,.23*size,.024,0xad6a34)
 }
 const smoke=[];
 function shop({side:s,z,kind}){
   const mem=kind==='merchant',noodles=kind==='noodles',edge=-1+s*2.15;
   const B=(u,y,v,w,h,d,c,lit=false)=>box(edge+s*u,y,z+v,w,h,d,c,lit);
   B(1.48,-.17,0,3.8,.34,4.12,dark);
   B(2.5,2.1,0,.4,4.4,4.1,iron);
   for(let i=0;i<7;i++)B(2.27,1.8,i*.57-1.71,.12,3.5,.52,0x5d3544);
   for(const v of [-1.84,1.84]){
     B(.33,1.51,v,.16,3.06,.16,dark);
     B(2,1.47,v,.18,2.94,.18,dark);
     for(const y of [.23,.96,2.62]) B(.33,y,v,.21,.17,.21,gold);
     B(1.1,2.7,v,2.54,.12,.17,iron);
     B(.02,2.56,v,.04,.5,.04,dark);
     lantern(edge+s*.02,2.17,z+v,.36,noodles?0:1);
   }
   for(let i=0;i<10;i++){
     const off=i*.402-1.81,c=noodles?0xbe402d:mem?0xbc152d:0x353da0;
     box(edge+s*1.01,3.05,z+off,2.94,.132,.408,i%3===0?0x861a36:c,false,0,0,s*.24);
     const hem=(i%2)*.054;
     B(-.41,2.59+hem,off,.105,.35,.41,c);
     B(-.41,2.42+hem,off,.115,.044,.41,0xff9a38,true);
   }
   B(.4,.42,0,.86,.84,3.65,0x6a3839);
   for(let j=0;j<13;j++)B(-.038,.43,j*.273-1.638,.075,.79,.25,pick([0x713331,0x642c30,0x824035]));
   for(let y of [.13,.79]) B(-.078,y,0,.082,.083,3.67,dark);
   for(const v of [-1.76,-.77,.77,1.76]){
     B(-.091,.452,v,.072,.69,.083,dark);for(let y of [.15,.77])B(-.106,y,v,.095,.125,.14,gold);
   }
   B(.33,.884,0,1.05,.10,3.8,0xb06645);
   B(-.11,.61,0,.055,.5,1.3,mem?0xc42028:0x342d67);
   B(-.12,.382,0,.062,.047,1.31,gold);
   for(let y of [1.01,1.57,2.14]){
     B(1.98,y,0,.52,.064,3.4,0x2c1f33);
     for(let j=0;j<10;j++)if(rand()>.15){
       const v=j*.34-1.53;
       if(mem)stock(edge+s*1.96,y+.15,z+v,.22,s);
       else B(1.92,y+.17,v,.23,.26,.18,pick([red,0x672c39,gold,iron,0xff832e]),j%4===0);
     }
   }
   if(mem){
     for(const sign of [-1,1])for(let i=0;i<4;i++){
       const v=sign*(.76+.24*i);
       for(let j=0;j<1+Math.floor(i*.85);j++)stock(edge+s*.12,.934+.12+j*.238,z+v,.232,s);
     }
     // The dealer's layered indigo cloak, squared hood, brass fastenings and offered hand.
     for(let j=0;j<6;j++)B(1.05,.94+j*.14,0,.79-.05*j,.185,1.4-.115*j,j%2?0x422173:0x3c1b65);
     B(.79,1.8,0,.84,.59,.88,0x623291);
     B(.47,1.76,.39,.39,.36,.19,0x50278d);
     B(.47,1.76,-.39,.39,.36,.19,0x50278d);
     B(.47,2,.0,.35,.15,.8,0x442269);
     B(.38,1.58,0,.35,.1,.76,0x43215e);
     B(.53,1.44,.52,.45,.26,.23,0x4d2076);
     B(.43,1.35,.49,.33,.06,.22,gold);
     B(.38,1.22,.47,.28,.22,.21,dark);
     B(.89,2.03,0,.71,.18,.72,0x572a7d);
     B(.33,1.77,.04,.16,.36,.61,0x170f22);
     B(.31,1.77,.326,.095,.34,.12,0x130c1a);
     for(const v of [-.14,.14]) B(.241,1.8,v+.04,.04,.163,.078,hot,true);
     for(let i=0;i<6;i++)B(.74-.039*i,1.51-i*.1,.33-i*.064,.09,.08,.096,0xffa11b,true);
     B(.29,1.23,-.1,.36,.41,.42,0x462373);B(.05,1.12,-.1,.78,.2,.29,0x612890);
     B(-.32,1.12,-.1,.22,.11,.25,0x9b6242);
     B(.46,1.41,.03,.13,.16,.15,gold);
     B(.55,2.1,0,.54,.11,.44,0x552380);
     B(.59,1.77,.46,.22,.21,.103,gold);
     B(.59,1.77,.52,.159,.156,.06,0x733945);
     B(.12,1.19,-.1,.145,.22,.34,gold);
     B(-.26,1.17,-.1,.27,.11,.27,gold);
     for(const v of [-.16,0,.16])B(-.038,1.15,v-.1,.21,.106,.102,dark);
     flare(edge+.3*s,1.8,z,.8,0xff9918,.39);
   } else if(noodles){
     for(let i of [-1,1]){
       let x=edge+s*.33,v=z+i*1.16;
       cyl(x,1.113,v,.61,.36,.61,0x93535a);
       cyl(x,1.299,v,.66,.054,.66,gold);cyl(x,1.33,v,.54,.022,.54,lamp,true);
       smoke.push([x,1.35,v]);
     }
     B(1,1.13,0,.49,.79,.52,0x302339);B(.93,1.52,0,.59,.44,.61,dark);
     for(const v of [-.122,.122])B(.62,1.54,v,.07,.17,.081,hot,true);
     for(let i=0;i<5;i++)cyl(edge+s*.89,1.76+i*.073,z,1.12-i*.2,.081,1.12-i*.2,0xbd7d45);
   } else {
     for(let i=0;i<6;i++)lantern(edge+s*.37,1.61+(i%3)*.255,z-1.28+.5*i,.32,i%3);
     for(let i=0;i<7;i++)B(.4,1.03,i*.43-1.3,.52,.19,.32,i%2?red:gold);
   }
   point(edge-s*.25,1.84,z,0xff7525,6.3,4.6);
   pool(edge-s*.33,z,2.24,0xff7926,.85);
   // Upper dwellings rising above the fabric roof.
   if(noodles)return;
   for(let level=0;level<4;level++){
     const y=4.31+level*2.64;
     B(2.38,y,0,2.77,2.67,4.16,level%2?0x382340:iron);
     B(2,y+1.23,0,2.58,.22,4.2,dark);
     for(let i=0;i<4;i++){
       B(.95,y+.18,i*.85-1.27,.14,1.28,.63,0x241933);
       for(let j=0;j<2;j++)B(.867,y+.45-j*.49,i*.85-1.27,.055,.39,.45,pick([lamp,0xe56a37,0x39263c]),true);
     }
   }
   const px=edge+s*1.81;
   cyl(px,5.14,z+2.2,.51,10.7,.51,iron);
   for(let j=1;j<=9;j+=1.55){
     cyl(px,j,z+2.2,.625,.166,.625,0x754052);
     cyl(px,j+.12,z+2.2,.55,.055,.55,0xfc6e15,true);
   }
 }
 stalls.forEach(shop);
 // Silhouettes from the character sheet: furnace porter and lantern helper.
 function citizen(x,y,z,scale,helper){
   function piece(a,b,c,w,h,d,col,lit=false){
     box(x+a*scale,y+b*scale,z+c*scale,w*scale,h*scale,d*scale,col,lit);
   }
   for(let sign of [-1,1]){
     piece(sign*.135,.15,0,.102,.23,.139,dark);
     piece(sign*.14,.087,.027,.169,.16,.24,iron);
     piece(sign*.308,.45,0,.143,.348,.18,0x59405c);
     piece(sign*.32,.416,.02,.145,.054,.21,gold);
   }
   piece(0,.465,0,.5,.423,.36,helper?0xb89c8a:iron);
   piece(0,.78,0,.489,.315,.33,helper?0xffdda1:0x725070);
   piece(0,.79,.162,.384,.199,.063,dark);
   for(let sign of [-1,1]){
     piece(sign*.082,.79,.197,.047,.088,.025,hot,true);
     if(helper)piece(sign*.113,1.02,0,.09,.282,.112,0xffddb4);
   }
   if(!helper){
     piece(0,.5,.194,.297,.31,.06,0x835044);
     piece(0,.5,.237,.221,.221,.03,0xff9928,true);
     piece(0,.5,.26,.119,.119,.025,0x622930);
   }
 }
 citizen(-3.33,1,1.88,1.42,false);
 citizen(.945,.939,17.38,.568,true);
 // Enclose the lift and carry the Exchange's ribbed metal silhouette over its roof.
 box(0,.16,-1.62,8,2,3.2,dark);
 box(0,2.51,-1.94,8,2.96,1.99,iron);
 box(0,4.12,-1.28,8.44,.28,3.6,dark);
 box(0,4.26,-1.28,8.26,.061,3.46,gold);
 for(let x of [-3.35,2.75]){
   cyl(x,4.87,-.82,.94,1.23,.94,iron);
   cyl(x,5.25,-.82,1,.145,1,0xe27a29,true);
   cyl(x,5.52,-.82,1.07,.15,1.07,dark);
   smoke.push([x,5.58,-.82]);
 }
 for(let x of [-4.16,4.16]){
   cyl(x,1.95,-.31,.53,4.32,.53,iron);
   for(let h of [.48,1.64,2.86,3.92])cyl(x,h,-.31,.62,.135,.62,gold);
 }

 // Satellite structures beneath the open bridge.
 for(let k=0;k<2;k++){
   let x=-6.1-k*.63;
   cyl(x,0,18,.48,10,.48,iron);
   for(let y=-4;y<5;y+=1.2)cyl(x,y,18,.54,.11,.54,gold);
   beam([x,4.99,18],[x,4.99,22],.48,iron);
 }
 for(let z of [6,10,14,18,22]){
    const x=-4.05;
    cyl(x,1.9,z,.14,4.3,.14,dark);
    for(let y of [.47,1.42,3.54,4])cyl(x,y,z,.192,.13,.192,gold);
    beam([x,4,z],[x+.54,4,z],.086,dark);
    lantern(x+.42,3.58,z,.42,0);
    if(z<22)line([x,3.8,z],[x,3.8,z+4],.45,dark,.034);
 }
 // Brass grilles and clamps on crates

 for(const [l,r,t,b] of blocks.slice(3)){
   const x=(l+r)/2,z=(t+b)/2;crate(x,0,z,.8);crate(x,.8,z,.5)
 }
 for(let s of [-1,1]){
   const x=-1+s*3;
   cyl(x,2,21.8,.18,4,.18,dark);lantern(x,4.12,21.8,.48);
   for(let z of [11.77,16.3,20])pool(x-s*.9,z,1.7,0xd35832,.41);
 }
 point(-1,3.75,18.46,0xffae5f,6.1,5.3);
 point(-1,3.6,7.58,0xff8832,5,5.1);
 point(.18,2.78,1.01,0xff8a32,7.6,5.6);
 for(let z of [18.5,13,7.6,2.14])pool(-1,z,1.75,0xff9949,.32);
 smoke.push([-4.4,-1,16.1],[-3.4,-1,8.48],[3.6,1.5,1.05],[1.3,-1,6.4]);
 box(-1,2.3,-.48,1.25,2.6,.15,0x211c48);
 const reveal=new T.Mesh(new T.PlaneGeometry(1.23,2.58),new T.MeshBasicMaterial({color:0xffe6a3}));
 reveal.position.set(-1,2.26,-.32);scene.add(reveal);
 const spill=point(-1,1.74,1.56,0xff9432,0,5.5);
 const aura=new T.Sprite(new T.SpriteMaterial({map:haloTexture(),color:0xffaa49,transparent:true,blending:T.AdditiveBlending,depthWrite:false}));
 aura.position.set(-1,2.05,.46);aura.scale.set(4.4,5.3,1);scene.add(aura);
 moving.push(()=>{const amount=Math.abs(door.rotation.y)/1.42;spill.intensity=1.25*amount;aura.material.opacity=.54*amount;reveal.visible=amount>.05});
 // Pack static geometry of the same kind into a handful of draw calls.
 for(const {geo,lit,matrices,colors} of batches.values()){
   const mat=lit?new T.MeshBasicMaterial():new T.MeshLambertMaterial({flatShading:true});
   if(!lit)mat.onBeforeCompile=shader=>{
     shader.vertexShader='varying vec3 wp;\n'+shader.vertexShader.replace('#include <project_vertex>',`
       wp=(instanceMatrix*vec4(position,1.)).xyz;
       #include <project_vertex>`);
     shader.fragmentShader='varying vec3 wp;\n'+shader.fragmentShader.replace('#include <color_fragment>',`
       #include <color_fragment>
       vec3 px=floor(wp*34.);
       float n=fract(sin(dot(mod(px,80.),vec3(12.73,23.43,17.33)))*5314.);
       float m=fract(sin(dot(mod(floor(px*.25),40.),vec3(21.3,17.1,43.2)))*8832.);
       diffuseColor.rgb*=.78+.22*n+.24*m;
       if (n>.992) diffuseColor.rgb+=vec3(.06,.029,.01);
     `);
   };
   const mesh=new T.InstancedMesh(geo,mat,matrices.length);mesh.userData.scenery=true;
   for(let i=0;i<matrices.length;i++){mesh.setMatrixAt(i,matrices[i]);mesh.setColorAt(i,colors[i])}
   scene.add(mesh);
 }
 // Fragmented neon reflections across wet tiles, layered over the Blender metal.
 const poolShape=new T.PlaneGeometry(1,1);
 const puddles=new T.InstancedMesh(poolShape,new T.ShaderMaterial({
   transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{time:clock},
   vertexShader:`varying vec2 v;varying vec3 c; varying vec3 wp;
   void main(){v=uv-.5;c=instanceColor;vec4 p=instanceMatrix*vec4(position,1.);wp=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}`,
   fragmentShader:`varying vec2 v;varying vec3 c;varying vec3 wp;uniform float time;
   float hash(vec2 p){return fract(sin(dot(mod(p,113.),vec2(12.9898,78.233)))*43758.54);}
   void main(){
   if(wp.y<.02 && (wp.z>22.||wp.z<6.||wp.x< -4.||wp.x>2.||(wp.z<10.&&(wp.x< -2.||wp.x>0.))))discard;
   if(wp.y>.95 && (wp.z>4.||wp.z<0.||abs(wp.x)>4.))discard;
   vec2 coord=wp.xz*vec2(18.,42.);
   float n=hash(floor(coord));
   float r=hash(floor(coord*vec2(.21,.17))+floor(.55*time+n*.11));
   float gloss=pow(max(0.,1.-length(v)*2.),2.);
   float strip=exp(-abs(v.x+(r-.5)*.11)*19.)*max(0.,1.-abs(v.y)*2.);
   gl_FragColor=vec4(c*(gloss*(.24+n*.37)+strip*(.18+step(.72,r)*.92+n*.39)),.83);
   }`
 }),pools.length);
 pools.forEach(([x,z,r,c],i)=>{
    tmp.position.set(x,z<4?1.006:.006,z);tmp.rotation.set(-PI/2,0,0);tmp.scale.set(r*1.5,r*2.45,1);tmp.updateMatrix();
    puddles.setMatrixAt(i,tmp.matrix);puddles.setColorAt(i,c);
 });
 scene.add(puddles);
 // Billboards for lantern diffusion, steam and the light on each memory.
 function haloTexture(){
   const data=new Uint8Array(64*64*4);
   for(let j=0;j<4096;j++){
     const x=(j%64-31.5)/32,y=(Math.floor(j/64)-31.5)/32;
     data.set([255,255,255,Math.round(255*Math.max(0,1-Math.hypot(x,y))**2.5)],4*j)
   }
   const map=new T.DataTexture(data,64,64);map.magFilter=map.minFilter=T.LinearFilter;map.needsUpdate=true;return map;
 }
 const fade=haloTexture();
 const haze=new T.InstancedMesh(poolShape,new T.ShaderMaterial({uniforms:{map:{value:fade}},transparent:true,depthWrite:false,blending:T.AdditiveBlending,
 vertexShader:`varying vec2 v;varying vec3 c;void main(){v=uv;c=instanceColor;
 vec4 p=viewMatrix*instanceMatrix[3];p.xyz*=.88;p.xy+=position.xy*instanceMatrix[0].x;gl_Position=projectionMatrix*p;}`,
 fragmentShader:`varying vec2 v;varying vec3 c;uniform sampler2D map;void main(){gl_FragColor=vec4(c,texture2D(map,v).a);}`}),glints.length);
 glints.forEach(([x,y,z,size,c],i)=>{tmp.position.set(x,y,z);tmp.rotation.set(0,0,0);tmp.scale.setScalar(size);tmp.updateMatrix();haze.setMatrixAt(i,tmp.matrix);haze.setColorAt(i,c)});
 scene.add(haze);
 const mist=new T.InstancedMesh(poolShape,new T.MeshBasicMaterial({color:0xc2acf9,transparent:true,map:fade,opacity:.26,depthWrite:false}),smoke.length*12);
 mist.frustumCulled=false;scene.add(mist);
 moving.push((t,camera)=>{
   smoke.forEach(([x,y,z],i)=>{
     for(let j=0;j<12;j++){
       const f=(t*.36+j/12)%1,k=(i===1||i===2)?.85:1.75;
       tmp.position.set(x+k*f*(.45+sin(j*3+t)*.36),y+f*k*1.98,z+.19*cos(j*2.45+t));
       tmp.scale.setScalar(k*(.43+f)*sin(PI*f));tmp.quaternion.copy(camera.quaternion);tmp.updateMatrix();mist.setMatrixAt(i*12+j,tmp.matrix);
     }
   });mist.instanceMatrix.needsUpdate=true;
 });
 const drops=[];
 for(let i=0;i<2800;i++){
   let x=rand()*22-12,y=rand()*12,z=rand()*30-3;
   drops.push(x,y,z,x+.018,y+.09+rand()*.16,z);
 }
 const rainGeo=new T.BufferGeometry();
 rainGeo.setAttribute('position',new T.Float32BufferAttribute(drops,3));
 const rain=new T.LineSegments(rainGeo,new T.ShaderMaterial({uniforms:{time:clock},transparent:true,depthWrite:false,
 vertexShader:`uniform float time;varying float a;void main(){
 vec3 p=position;p.y=mod(p.y-time*6.8,12.)-1.;p.x+=.12*p.y;
 vec4 mv=viewMatrix*vec4(p,1.);a=.45*step(.15,p.y)*step(p.y,10.45)*smoothstep(.7,3.,-mv.z)*(1.-smoothstep(8.,18.,-mv.z));gl_Position=projectionMatrix*mv;}`,
 fragmentShader:`varying float a;void main(){gl_FragColor=vec4(.74,.8,1.,a);}`}));
 scene.add(rain);
 const cubes=memories.map(([x,y,z])=>{
   const g=new T.Group();scene.add(g);g.position.set(x,y,z);
   const cubeMat=new T.MeshBasicMaterial({color:0xff9a0f}),band=new T.MeshBasicMaterial({color:0xfffac7});
   function block(n,sz,material){const m=new T.Mesh(boxGeo,material);m.scale.set(n,n,n);m.position.z=sz;g.add(m);return m}
   block(.325,0,cubeMat);
   // The three active memories carry a hovering diamond.
   const marker=new T.Mesh(new T.OctahedronGeometry(.088),band);
   marker.scale.y=1.6;marker.position.y=.49;g.add(marker);
   const edges=new T.LineSegments(new T.EdgesGeometry(new T.BoxGeometry(.329,.329,.329)),new T.LineBasicMaterial({color:0xfffbc3}));g.add(edges);
   for(let side=0;side<4;side++){
     for(const [w,dep,mat] of [[.23,.164,band],[.184,.166,cubeMat],[.068,.168,band]]){
       const m=block(w,0,mat);m.scale.z=.003;m.rotation.y=side*PI/2;m.translateZ(dep);
     }
   }
   const spark=new T.Sprite(new T.SpriteMaterial({map:fade,transparent:true,blending:T.AdditiveBlending,depthWrite:false,color:0xff9b0a,opacity:.7}));
   spark.scale.set(1.34,1.34,1);scene.add(spark);
   const dust=new T.InstancedMesh(boxGeo,band,11);scene.add(dust);dust.frustumCulled=false;
   moving.push((t,camera)=>{
     dust.visible=spark.visible=g.visible;if(!g.visible)return;
     g.rotation.y=t*1.1;g.rotation.z=sin(t*1.2)*.10;
     g.position.y=y+.16+.073*sin(t*2.43);
     spark.position.copy(g.position).lerp(camera.position,.044);
     for(let j=0;j<11;j++){
       const f=(t*.55+j/11)%1;
       tmp.position.set(x+.29*cos(j*13+t),g.position.y+f*.79-.22,z+.28*sin(j*13+t));tmp.rotation.set(0,t,0);tmp.scale.setScalar(.032*sin(PI*f));tmp.updateMatrix();dust.setMatrixAt(j,tmp.matrix)
     }
     dust.instanceMatrix.needsUpdate=true;
   });
   return g;
 });
 return {cubes,door,fade,clock,update(t,camera){clock.value=t;moving.forEach(f=>f(t,camera))}};
}
