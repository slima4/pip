let ctx,master;
export let muted=false;
export function init(){
 if(ctx){if(ctx.state==='suspended')ctx.resume();return}
 if(!window.AudioContext)return;
 ctx=new AudioContext();master=ctx.createGain();master.gain.value=muted?0:.45;master.connect(ctx.destination);
 const data=ctx.createBuffer(1,ctx.sampleRate*3,ctx.sampleRate);
 const wave=data.getChannelData(0);
 for(let i=0;i<wave.length;i++)wave[i]=(Math.random()-.5)*.108;
 const noise=ctx.createBufferSource(),filter=ctx.createBiquadFilter();
 filter.type='lowpass';filter.frequency.value=2100;noise.buffer=data;noise.loop=true;
 noise.connect(filter).connect(master);noise.start();
}
export function toggle(){
 muted=!muted;
 if(master) master.gain.setTargetAtTime(muted?0:.45,ctx.currentTime,.02);
}
export function note(hz,len=.55,vol=.16,delay=0,slide=1){
 if(!ctx||muted)return;
 const t=ctx.currentTime+delay,amp=ctx.createGain(),o=ctx.createOscillator();
 o.frequency.setValueAtTime(hz,t);o.frequency.exponentialRampToValueAtTime(hz*slide,t+len);
 amp.gain.setValueAtTime(.0001,t);amp.gain.exponentialRampToValueAtTime(vol,t+.009);
 amp.gain.exponentialRampToValueAtTime(.0001,t+len);
 o.connect(amp).connect(master);o.start(t);o.stop(t+len);
}
