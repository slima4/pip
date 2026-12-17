export const spawn={x:-1,z:18.8};
export const stalls=[
  {side:1,z:16.05,kind:'merchant'}, {side:1,z:11.86,kind:'lights'},
  {side:-1,z:13.05,kind:'noodles'}
];
export const memories=[[.75,1.25,15.95],[-2.65,1.25,12.25],[2.65,2.1,2.25]];
// The Blender stair has six treads. Ease the step up as the front boot crosses each lip.
export function height(z){
  const n=Math.max(0,Math.min(6,(6.12-z)*3));
  const tread=Math.floor(n),f=Math.min(1,(n-tread)*1.45);
  return (tread+f*f*(3-2*f))/6;
}
// Walkable union inset from the rails. Overlap the three zones at each join.
const path=[[-3.61,1.61,10.36,21.6],[-1.59,-.41,3.54,10.55],[-3.56,3.56,.86,3.61]];
export const blocks=stalls.map(({side,z})=>side>0?[1.09,4,z-1.94,z+1.94]:[-6,-3.09,z-1.94,z+1.94]);
blocks.push([-3.95,-3.06,17.8,19.1],[1.22,2.1,19.8,20.8],[-3.9,-2.81,1.56,2.21]);
const facades=blocks.slice(0,3);
export function allowed(x,z) {
  return path.some(([l,r,t,b])=>x>=l&&x<=r&&z>=t&&z<=b)
    && blocks.every(([l,r,t,b])=>Math.hypot(x-Math.min(r,Math.max(x,l)),z-Math.min(b,Math.max(z,t)))>=.27);
}
export function move(p,dx,dz) {
  const count=Math.ceil(Math.hypot(dx,dz)/.04);
  for(let i=0;i<count;i++){
    if(allowed(p.x+dx/count,p.z))p.x+=dx/count;
    if(allowed(p.x,p.z+dz/count))p.z+=dz/count;
  }
}
export function cameraBlock(x,y,z){
  return (z<.72&&Math.abs(x)<4.2&&y<6.4)||
    (y<3.42&&facades.some(([l,r,t,b])=>x>l-.13&&x<r+.13&&z>t-.15&&z<b+.15))||
    (y<1.17&&z>0&&z<4.2&&Math.abs(x)<4.2);
}
