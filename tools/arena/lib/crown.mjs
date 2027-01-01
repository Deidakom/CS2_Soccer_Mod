// Twin inclined space frames. Keep the existing bowl, scoreboard positions,
// entrances, playing volume and Spidercam mounts independent of this shell.
import { P, BANNER, BANNERS, RING, ROOF, roofD, roofZ, station, TRUSS_STATIONS, BACKWALL } from "../layout.mjs";
import { vec } from "./mesh.mjs";
const { add, sub, norm, mul, cross } = vec;
const metal = name => "materials/soccermod_arena/" + name + ".vmat";
const white = metal("steel_white"), dark = metal("fascia"), light = metal("edge_light");
const shell = { group: "crown", solid: false };
const keys = [[-1,-1],[1,-1],[1,1],[-1,1]];
const uv = [[0,1],[1,1],[1,0],[0,0]];
export function buildCrown(scene) {
  function beam(mat,a,b,w,h=w) {
    const axis = norm(sub(b,a));
    const across = norm(cross(axis, Math.abs(axis[2]) > .98 ? [1,0,0] : [0,0,1]));
    const other = cross(axis,across);
    const section = p => keys.map(([x,y])=>add(p,add(mul(across,x*w/2),mul(other,y*h/2))));
    scene.prism(mat,section(a),section(b),128,shell);
  }
  // Feet land on the back of the roof. Each chord has a continuous section
  // through its joints so the sky cannot show between consecutive segments.
  const [footX,footY] = P(36,1310,0);
  const base = roofZ(36,.077) - 16;
  for (const sign of [-1,1]) {
    const stationAt = (t,dx,dz) => [sign*(footX-1280*(1-t*t)+dx),footY*t,base+(2080-base)*(1-t*t)+dz];
    const chords = [[-52,0,29,white],[52,0,29,white],[0,105,33,white],[-53,18,8,light]];
    const count = 40;
    for(let i=0;i<count;i++) {
      const t=i*2/count-1, next=(i+1)*2/count-1;
      const a = chords.map(([dx,dz])=>stationAt(t,dx,dz));
      const b = chords.map(([dx,dz])=>stationAt(next,dx,dz));
      chords.forEach(([dx,dz,w,mat],j)=>{
        const profile = point => keys.map(([x,y])=>add(point,[x*w/2,0,y*w/2]));
        scene.prism(mat,profile(a[j]),profile(b[j]),120,shell,
          [...(i ? ["bottom"] : []), ...(i+1<count ? ["top"] : [])]);
      });
      for(const j of [0,1]) {
        beam(white,a[i%2 ? 2 : j],b[i%2 ? j : 2],13);
        if(i%2===0) beam(white,a[j],a[2],11);
      }
      beam(dark,a[i%2],b[1-i%2],9);
      if(i%2===0) beam(white,a[0],a[1],12);
    }
    for(const end of [-1,1]) {
      const foot = stationAt(end,0,0);
      beam(white,add(foot,[0,0,BACKWALL.top-base]),add(foot,[0,0,54]),120,110);
      beam(dark,add(foot,[0,0,-12]),add(foot,[0,0,23]),152,142);
    }
    for (const i of TRUSS_STATIONS) {
      const [x,y,z] = P(i,240,roofZ(i,1));
      if(x*sign<1400) continue;
      const t = Math.round(y/footY*20)/20;
      beam(white,stationAt(t,-52,0),[x,y,z],6);
      if(Math.abs(t)<.66) beam(white,stationAt(t,52,0),P(i,1300,roofZ(i,.085)),7);
    }
  }

  // Tilted, segmented banks with dark visors, clear of the video walls and cable sockets.
  for(const i of TRUSS_STATIONS) {
    const s=station(i), tangent=[-s.ny,s.nx,0], outward=[s.nx,s.ny,0];
    const origin=P(i,230,roofZ(i,1)-32);
    if(Math.abs(origin[0])<350 || Math.abs(Math.abs(origin[1])-1989)<75) continue;
    // A bank is 170 wide. Slide it along the roof edge until it is 12 clear of the nearest waving banner.
    const clear=85+BANNER.width/2+12;
    let slide=0;
    for(const b of BANNERS) {
      const to=[b.x-origin[0],b.y-origin[1],0], along=to[0]*tangent[0]+to[1]*tangent[1];
      if(Math.hypot(to[0],to[1])<clear+40 && Math.abs(along)<clear) slide=along-(along>0?1:-1)*clear;
    }
    const at=(x,d,h)=>add(origin,add(mul(tangent,x+slide),[s.nx*d,s.ny*d,h]));
    for(const x of [-55,55]) beam(dark,at(x,16,5),at(x,16,-38),8);
    const panel=(d,h)=>[at(-85,d,h),at(85,d,h),at(85,d-28,h+45),at(-85,d-28,h+45)];
    scene.prism(dark,panel(9,-57),panel(29,-55),80,shell);
    const normal=add(mul(outward,-1),[0,0,-.62]);
    for(const x of [-40,40]) {
      scene.quad(metal("floodlight"),at(x-38,5,-54),at(x+38,5,-54),
        at(x+38,-19,-15),at(x-38,-19,-15),uv,normal,shell);
    }
    beam(white,at(-85,-18,-12),at(85,-18,-12),7);
  }

  // Four overlapping ribbons above the existing banner tops. The open lower
  // concourse and all gate widths stay unchanged. Continuous seams wrap at N.
  const N=RING.N;
  // Glazed clerestory closes the gap behind the last row. The curtain wall
  // is outside the parapet and below the eaves. Repeat mullions at frame lines.
  const glassD = 1325, u = (ROOF.dEave-glassD)/(ROOF.dEave-ROOF.dInner);
  const sill = i => P(i,glassD,BACKWALL.top);
  const head = i => P(i,glassD,roofZ(i,u)-ROOF.deck);
  for (let i=0;i<N;i++) {
    const s = station(i);
    scene.quad(metal("vip_glass"),sill(i),sill(i+1),head(i+1),head(i),uv,[s.nx,s.ny,0],{...shell,twoSided:true});
    if (i%2===0) beam(white,sill(i),head(i),6);
  }
  for(const i of TRUSS_STATIONS) {
    // Follow the same deck breakpoints as geometry.mjs.
    const rib = t => P(i,roofD(t),roofZ(i,t)+3);
    const breaks = [0,.06,.2,.35,.5,ROOF.glassFrom];
    for(let k=1;k<breaks.length;k++) beam(metal("steel_roof"),rib(breaks[k-1]),rib(breaks[k]),8,9);
  }
  for(let k=0;k<4;k++) {
    function edge(i,offset,d) {
      const a=2*Math.PI*i/N;
      const wave=30*Math.cos(4*a+k*.34)+9*Math.sin(8*a);
      return P(i,1394+d+14*Math.cos(8*a+k),603+110*k+wave+offset);
    }
    for(let i=0;i<N;i++) {
      const s=station(i);
      const face=(mat,ha,da,hb,db,normal)=>scene.quad(mat,edge(i,ha,da),edge(i+1,ha,da),
        edge(i+1,hb,db),edge(i,hb,db),uv,normal,shell);
      face(k%2 ? metal("steel_roof") : white,0,0,91,36,[s.nx,s.ny,0]);
      face(k===0 || k===3 ? light : dark,91,36,99,36,[s.nx,s.ny,0]);
      face(dark,99,36,106,-3,[0,0,1]);
      if(k===0) face(dark,0,-87,0,0,[0,0,-1]);
      if(i%5===0) beam(dark,edge(i,0,-73),edge(i,89,29),10);
    }
  }
}
