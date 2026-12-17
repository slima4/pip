import test from 'node:test';
import assert from 'node:assert/strict';
import {spawn,height,allowed,move,cameraBlock,memories} from './src/street.js';
test('entry rail, counters, crates and landing stay solid during large frame steps',()=>{
 const p={...spawn};
 move(p,0,50);assert.ok(p.z<=21.61&&p.z>=21.54);
 move(p,0,-5.5);move(p,6,0);assert.ok(p.x<=.83);
 move(p,-5,0);move(p,0,5);assert.ok(p.z<17.55);
 assert.ok(!allowed(-3.3,1.9)&&!allowed(3.9,1));
});
test('whole route stays connected and all memories are reachable',()=>{
 const p={...spawn};
 for(const [x,z] of [[.45,16],[-2.25,12.5],[-1,11],[-1,7],[-1,2.4],[2.65,2.4],[-1,2.4],[-1,1]]){
    move(p,x-p.x,z-p.z);assert.ok(Math.hypot(p.x-x,p.z-z)<.001);
 }
 for(const [x,,z] of memories)assert.ok(allowed(x,z));
 move(p,0,17.8);assert.ok(Math.abs(p.z-spawn.z)<.001);
});
test('bridge rails confine movement and stair climbs one metre without a jump',()=>{
 const p={x:-1,z:7};
 move(p,10,0);assert.ok(p.x<-.4);move(p,-20,0);assert.ok(p.x> -1.60);
 assert.equal(height(7),0);assert.equal(height(4),1);
 for(let z=6.5;z>3.9;z-=.01){
    const dh=height(z-.01)-height(z);assert.ok(dh>=0&&dh<.012);
 }
});
test('camera collision volumes include solid stalls and the exchange wall',()=>{
 assert.ok(cameraBlock(1.7,1.8,16)&&cameraBlock(-1,2.4,0));
 assert.ok(!cameraBlock(-1,1.85,17));
});
