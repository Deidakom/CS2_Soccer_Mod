// Run from the repository with node tools/arena/arena-matchday.mjs SOURCE.vmap NEW_DIRECTORY
import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {Img, makeNoise} from './lib/img.mjs';
import {bladeField, grassImage} from './lib/grass.mjs';
import {vmat} from './lib/vmat.mjs';

const [, , source, dest] = process.argv;
const bytes = fs.readFileSync(source);
const digest = createHash('sha256').update(bytes).digest('hex');
if (digest !== '4909304214832a3986812cf9a9584fd4c4d828d9ae761f01f414e7b1f11eba1e')
  throw Error('Expected the original Arena VMAP from 18 October.');
const dir = 'materials/soccermod_matchday';
fs.mkdirSync(dest); // Never overwrite an earlier build.
fs.mkdirSync(path.join(dest, dir), {recursive:true});
fs.mkdirSync(path.join(dest,'maps'));
const file = name => path.join(dest,dir,name);
const save = (name, data) => fs.writeFileSync(file(name+'.vmat'),data);
const pi = Math.PI;
function turf() {
  const size=2048;
  const quadrant=(x,y)=>(x>=size/2?1:0)+(y>=size/2?2:0);
  const lean=[pi/2,0,pi,pi*1.5], palette=[[50,85,40],[57,96,46],[57,96,46],[65,106,52]];
  const blades=bladeField(size,(x,y)=>lean[quadrant(x,y)]+.11*Math.sin(16*pi*y/size),630000,510);
  const noise=makeNoise(1664);
  const {color,height}=grassImage(size,blades,(x,y)=>{
    const c=palette[quadrant(x,y)], v=noise(x/size,y/size,8)-.5;
    return [c[0]+v*7,c[1]+v*3,c[2]-v*4];
  },511,.053);
  color.png(file('pitch_grass_color.png'));
  color.setHeight(height).normalMap(.55).png(file('pitch_grass_normal.png'));
  new Img(size,size).fill((x,y)=>{
    const value=245-blades.field[y*size+x]*28;
    return [value,value,value];
  }).png(file('pitch_grass_rough.png'));
  save('pitch_grass',vmat(dir,'pitch_grass',{pitch:true,rough:.93},{}).replace(
    /("TextureLayer1Roughness"\s*)"[^"]+"/,'$1"'+dir+'/pitch_grass_rough.png"'));
}
function net() {
  const size=512;
  // A single cell, wrapping at both edges. Alternate rope directions at the knot.
  const shape=(x,y)=>{
    const a=x-255.5,b=y-255.5, d=Math.min(Math.abs(a),Math.abs(b)), r=Math.hypot(a,b);
    const across=Math.abs(a)<Math.abs(b)?a:b, along=across===a?b:a;
    const wave=Math.cos(2*pi*(along*56/size+across/18));
    const body=Math.max(0,1-(d/10)**2), knot=Math.max(0,1-(r/17)**2);
    return [Math.max(0,Math.min(1,10.6-d+wave*.5,1),Math.min(1,17.4-r)),
      Math.max(Math.sqrt(body)*6,Math.sqrt(knot)*8)+wave*.5*body,
      1+wave*.09-.10*(1-body)+.04*knot];
  };
  const rope=new Img(size,size).fill((x,y)=>{
    const k=shape(x,y)[2]; return [211*k,222*k,227*k];
  });
  rope.png(file('goal_net_color.png'));
  rope.setHeight((x,y)=>shape(x,y)[1]).normalMap(.85).png(file('goal_net_normal.png'));
  new Img(size,size).fill((x,y)=>Array(3).fill(255*shape(x,y)[0])).png(file('goal_net_trans.png'));
  save('goal_net',vmat(dir,'goal_net',{twoSided:true,translucent:true,rough:.74},{alpha:true,normal:true})
    .replace('\n}', '\n\t"g_vTexCoordScale" "[0.320 0.320]"\n\t"SystemAttributes"\n\t{\n\t\t"PhysicsSurfaceProperties" "glass"\n\t}\n}'));
}
function boards() {
  const w=2048,h=256;
  // Existing six non-solid shells use different UV offsets. No mirrored lettering.
  const noise=makeNoise(1280);
  const panel=new Img(w,h).fill((x,y,u,v)=>{
    const weave=2*Math.sin(2*pi*(x+y)/8)*Math.cos(2*pi*(x-y)/8);
    const seam=x%256<3?-8:x%256===3?4:0;
    const k=weave+seam+4*(noise(u,v,16)-.5);
    // neutral matt grey, no coloured stripes
    return [62+k,62+k,63+k];
  });
  panel.png(file('pitch_board_color.png'));
  panel.setHeight((x,y)=>x%256<3?-.7:.08*Math.sin(2*pi*(x+y)/8))
    .normalMap(.55).png(file('pitch_board_normal.png'));
  save('pitch_board',vmat(dir,'pitch_board',{rough:.85,metal:0},{normal:true}));
}
let map=bytes.toString('utf8');
for(const [name,count] of [['pitch_grass',92],['goal_net',9],['pitch_board',6]]){
  const before='materials/soccermod_arena/'+name+'.vmat';
  if(map.split(before).length-1!==count) throw Error(name);
  map=map.replaceAll(before,dir+'/'+name+'.vmat');
}
if(!Buffer.from(map.replaceAll(dir+'/', 'materials/soccermod_arena/')).equals(bytes)) throw Error('Unexpected edits');
turf(); net(); boards();
fs.writeFileSync(path.join(dest,'maps','soccer_soccermod_arena.vmap'),map);
console.log('Verified source, changed only pitch, net and board material references.');
