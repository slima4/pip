import * as T from 'three';
// Reflect the shopfronts and lanterns in the lower street. Projecting on the
// existing tiles keeps the reflection inside each actual walking surface.
export function wetDeck(renderer,scene,camera,market,clock){
 const mirror=new T.PerspectiveCamera();
 const projection=new T.Matrix4(),target=new T.WebGLRenderTarget(384,240);
 const mirrorScene=new T.Scene();
 mirrorScene.fog=new T.FogExp2(0x282054,.052);
 mirrorScene.background=new T.Color(0x17142e);
 const black=new T.MeshBasicMaterial({color:0x20172e});
 for(const obj of scene.children){
   if(!obj.userData.scenery)continue;
   const reflected=new T.InstancedMesh(obj.geometry,obj.material.isMeshBasicMaterial?obj.material:black,obj.count);
   reflected.instanceMatrix=obj.instanceMatrix;
   if(obj.material.isMeshBasicMaterial)reflected.instanceColor=obj.instanceColor;
   mirrorScene.add(reflected);
 }
 const wet=new Set();
 market.traverse(o=>{if(o.isMesh&&o.material.name.includes('Rain'))wet.add(o.material)});
 for(const m of wet){
   m.roughness=.59;
   m.onBeforeCompile=shader=>{
     shader.uniforms.street={value:target.texture};
     shader.uniforms.project={value:projection};
     shader.uniforms.clock=clock;
     shader.vertexShader='varying vec3 streetCoord;\n'+shader.vertexShader.replace('#include <project_vertex>',`
       vec4 fp=vec4(transformed,1.);
       #ifdef USE_INSTANCING
         fp=instanceMatrix*fp;
       #endif
       streetCoord=(modelMatrix*fp).xyz;
       #include <project_vertex>`);
     shader.fragmentShader=`varying vec3 streetCoord;
       uniform sampler2D street;
       uniform mat4 project;
       uniform float clock;
       float noise2(vec2 a){return fract(sin(dot(mod(a,120.),vec2(23.103,19.134)))*8521.432);}
     `+shader.fragmentShader.replace('#include <opaque_fragment>',`
        if(streetCoord.y<.03&&normal.y>-.6){
          vec4 vp=project*vec4(streetCoord,1.);
          vec2 pos=.5+.5*vp.xy/vp.w;
          vec2 st=streetCoord.xz;
          float streak=noise2(floor(st*vec2(9.,39.)));
          float rip=noise2(floor(st*vec2(2.,6.)));
          float rain=noise2(floor(st*vec2(24.,46.))+floor(clock*6.));
          vec2 shift=vec2((streak-.5)*.021,(rip-.5)*.047+(rain-.5)*.013);
          vec3 shine=texture2D(street,pos+shift).rgb;
          float wetness=.12+streak*.32+smoothstep(.75,.95,rip)*.16;
          outgoingLight += shine*wetness+vec3(.012,.012,.027)*streak;
        }
        #include <opaque_fragment>
     `);
   }
 }
 const look=new T.Vector3(),last=new T.Vector3(100,0,0),lastQ=new T.Quaternion();
 return ()=>{
   if(camera.position.z<2)return;
   if(camera.position.distanceToSquared(last)<.0008&&camera.quaternion.angleTo(lastQ)<.007)return;
   last.copy(camera.position);lastQ.copy(camera.quaternion);
   mirror.position.copy(camera.position);mirror.position.y*=-1;
   camera.getWorldDirection(look);look.y*=-1;mirror.lookAt(look.add(mirror.position));
   mirror.projectionMatrix.copy(camera.projectionMatrix);
   mirror.updateMatrixWorld();projection.multiplyMatrices(mirror.projectionMatrix,mirror.matrixWorldInverse);
   renderer.setRenderTarget(target);renderer.render(mirrorScene,mirror);renderer.setRenderTarget(null);
 }
}
