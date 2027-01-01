import test from "node:test";
import assert from "node:assert/strict";
import { Scene, polyArea } from "../tools/arena/lib/mesh.mjs";
import { buildCrown } from "../tools/arena/lib/crown.mjs";
import { SKY, VIDEO_WALL } from "../tools/arena/geometry.mjs";
import { P, RING, roofZ, BANNER, BANNERS } from "../tools/arena/layout.mjs";

// Clip actual triangles to the box. A long inclined stay extends from
// over the pitch to a lower point far outside the cable envelope.
function entersBox(face, limits) {
  function intersects(points) {
    for(let i=0;i<limits.length;i++) for(const sign of [-1,1]) {
      const clipped=[];
      for(let j=0;j<points.length;j++) {
        const a=points[j], b=points[(j+1)%points.length];
        const d=sign*a[i]-limits[i], e=sign*b[i]-limits[i];
        if(d<=0) clipped.push(a);
        if((d<=0)!==(e<=0)) clipped.push(a.map((x,k)=>x+(b[k]-x)*d/(d-e)));
      }
      if (!clipped.length) return false;
      points=clipped;
    }
    return true;
  }
  return face.pts.slice(2).some((c,i)=>intersects([face.pts[0],face.pts[i+1],c]));
}

test("Arena architecture clears the sky, video displays, gate banners and cable envelope", () => {
  const scene = new Scene();
  buildCrown(scene);
  const unique = new Set();
  const anchors = [1506.43,1989.38,1291.44];
  const screenTop = roofZ(RING.N/4,1)-VIDEO_WALL.drop;
  const screenY = P(RING.N/4,VIDEO_WALL.d,0)[1];
  let max = 0;
  for (const face of scene.faces) {
    assert.equal(face.solid,false);
    assert.ok(polyArea(face.pts)>1);
    const key = face.pts.map(p=>p.map(x=>x.toFixed(3)).join(",")).sort().join("|");
    assert.ok(!unique.has(key), "duplicate panel");
    unique.add(key);
    const bounds = [0,1,2].map(axis => {
      const values = face.pts.map(p=>p[axis]);
      const lo = Math.min(...values), hi = Math.max(...values);
      return [lo<=0 && hi>=0 ? 0 : Math.min(Math.abs(lo),Math.abs(hi)),Math.max(Math.abs(lo),Math.abs(hi))];
    });
    const [[x,xMax],[y,yMax],[z,zMax]]=bounds;
    max = Math.max(max,zMax);
    assert.ok(xMax<SKY.x && yMax<SKY.y && zMax<SKY.z1-64);
    assert.ok(z>550, "clear of the highest facade banner");
    assert.ok(!entersBox(face,anchors.map(n=>n+5)), "inside possible cable envelope "+JSON.stringify(face.pts));
    assert.ok(x>VIDEO_WALL.width/2+20 || yMax<screenY-100 || y>screenY+100 || z>screenTop+5 || zMax<screenTop-VIDEO_WALL.height-5, "overlaps screen");
  }
  assert.ok(max>2000);
  assert.ok(scene.faces.length<12500);
});

test("Perimeter windows follow whole storeys, leaving the skyline roofs clear", async () => {
  const { buildWorld, WM } = await import("../tools/arena/world.mjs");
  const { scene } = buildWorld();
  const facade=scene.faces.filter(f=>f.material===WM("city_facade"));
  assert.ok(facade.length>0);
  for (const f of facade) {
    assert.ok(Math.abs(f.n[2])<.001);
    for(const [u,v] of f.uvs) {
      assert.ok(Math.abs(u*8-Math.round(u*8))<.0001);
      assert.ok(Math.abs(v*4-Math.round(v*4))<.0001);
    }
  }
});

// Does the face reach into the box? Clips it by each pair of planes: [axis, from, to].
function reaches(face, planes) {
  let pts=face.pts;
  for(const [axis,from,to] of planes) for(const [sign,limit] of [[1,to],[-1,-from]]) {
    const out=[];
    for(let j=0;j<pts.length;j++) {
      const a=pts[j], b=pts[(j+1)%pts.length];
      const d=sign*a.reduce((s,x,k)=>s+x*axis[k],0)-limit, e=sign*b.reduce((s,x,k)=>s+x*axis[k],0)-limit;
      if(d<=0) out.push(a);
      if((d<=0)!==(e<=0)) out.push(a.map((x,k)=>x+(b[k]-x)*d/(d-e)));
    }
    if(!out.length) return false;
    pts=out;
  }
  return true;
}

test("Floodlight banks stay clear of the waving banners", () => {
  const scene = new Scene();
  buildCrown(scene);
  assert.equal(BANNERS.length,8);
  for(const b of BANNERS) {
    const {nx,ny}=RING.stations[Math.round(b.i)%RING.N];
    const t=[-ny,nx,0], n=[nx,ny,0], along=b.x*t[0]+b.y*t[1], out=b.x*nx+b.y*ny;
    const box=[[t,along-BANNER.width/2,along+BANNER.width/2],[n,out-30,out+30],[[0,0,1],b.z-BANNER.height,b.z-1]];
    assert.ok(!scene.faces.some(f=>reaches(f,box)), `crown reaches into the banner at ${b.x.toFixed(0)}, ${b.y.toFixed(0)}`);
  }
});

test("A closed door ends both team corridors, and nothing else stands in the way to it", async () => {
  const { buildWorld, frame, INTERIOR, TEAMS } = await import("../tools/arena/world.mjs");
  const { scene } = buildWorld();
  const { corridor, hall } = INTERIOR, solid=scene.faces.filter(f=>f.solid);
  for(const {i0} of TEAMS) {
    const f=frame(i0), o=f.at(0,0,0), out=o[0]*f.n[0]+o[1]*f.n[1], side=o[0]*f.t[0]+o[1]*f.t[1];
    const at=(d0,d1,w,z)=>[[f.n,out+d0,out+d1],[f.t,side+w-2,side+w+2],[[0,0,1],z-2,z+2]];
    for(let w=-corridor.half+4; w<=corridor.half-4; w+=8) for(let z=-32+4; z<=hall.top-4; z+=8)
      assert.ok(solid.some(q=>reaches(q,at(corridor.d1-14,corridor.d1+2,w,z))), `gap in the door at w ${w}, z ${z}`);
    // a player (32 wide, 72 high, 18 step) still walks the corridor up to the door
    const walk=[[f.n,out+hall.d1+20,out+corridor.d1-20],[f.t,side-16,side+16],[[0,0,1],-32+18,-32+72]];
    assert.ok(!solid.some(q=>reaches(q,walk)));
  }
});
