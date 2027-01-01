#!/usr/bin/env node
// "Arena Vision" spidercam pod (Arena and v8): a TV camera pod hanging on 4 cables
// (the cables are CBeams from the plugin). Box body + lens + gimbal plate,
// dark grey, a red self-lit tally light. Faces +x, origin at the cable mount
// (top centre), so the plugin can aim it at the ball with yaw/pitch.
//
// usage: node tools/atmo/generate-spidercam.mjs <addon content dir>
import fs from "node:fs";
import path from "node:path";
import { meshDmx, vmdlText } from "./dmx-lib.mjs";

const out = process.argv[2];
if (!out) { console.error("usage: generate-spidercam.mjs <addon content dir>"); process.exit(1); }
const SOURCE = "tools/atmo/generate-spidercam.mjs";
const MODEL = "models/soccermod/atmo/spidercam";
const MAT_BODY = "materials/soccermod/atmo/spidercam_body.vmat";
const MAT_GLASS = "materials/soccermod/atmo/spidercam_glass.vmat";
const MAT_TALLY = "materials/soccermod/atmo/spidercam_tally.vmat";

function mesh(name, material, boxes) {
  const m = { name, material, positions: [], normals: [], uvs: [], weights: [], indices: [], faces: [] };
  for (const [x0, y0, z0, x1, y1, z1] of boxes) {
    const faces = [
      [[1, 0, 0], [[x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [x1, y0, z1]]],
      [[-1, 0, 0], [[x0, y1, z0], [x0, y0, z0], [x0, y0, z1], [x0, y1, z1]]],
      [[0, 1, 0], [[x1, y1, z0], [x0, y1, z0], [x0, y1, z1], [x1, y1, z1]]],
      [[0, -1, 0], [[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]]],
      [[0, 0, 1], [[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]]],
      [[0, 0, -1], [[x0, y1, z0], [x1, y1, z0], [x1, y0, z0], [x0, y0, z0]]],
    ];
    for (const [n, quad] of faces) {
      const b = m.positions.length;
      quad.forEach((p, i) => { m.positions.push(p); m.normals.push(n); m.uvs.push([[0, 0], [1, 0], [1, 1], [0, 1]][i]); m.weights.push([1, 0]); m.indices.push([0, 0]); });
      m.faces.push([b, b + 1, b + 2, b + 3]);
    }
  }
  return m;
}
const bones = [{ name: "root", pos: [0, 0, 0] }];
const body = mesh("spidercam", MAT_BODY, [
  [-6, -14, -4, 6, 14, 0],        // cable mount plate
  [-2, -2, -14, 2, 2, -4],        // gimbal post
  [-18, -13, -36, 18, 13, -14],   // camera body
  [-9, -15, -12, 9, 15, -9],    // stabilizer yoke and side brackets
  [-7, -16, -27, 7, -14, -10],
  [-7, 14, -27, 7, 16, -10],
  [-6, -14, -26, 6, 14, -21],
  [-20, -8, -13, -16, -6, -6],
  [-20, 6, -13, -16, 8, -6],
  [-20, -8, -15, -16, 8, -13],
  [-24, -10, -32, -18, 10, -18],  // back unit
]);
// Lathe around the optical axis. Shared root and two weights match meshDmx.
function lensPart(m, x0, r0, x1, r1) {
  const count = 20;
  for (let k = 0; k < count; k++) {
    const start = m.positions.length;
    const ring = r1 === 0 ? [[x0,r0,k], [x0,r0,k+1], [x1,0,k]] :
      [[x0,r0,k], [x0,r0,k+1], [x1,r1,k+1], [x1,r1,k]];
    for (const [x,r,i] of ring) {
      const a = i * 2 * Math.PI / count, y = Math.cos(a), z = Math.sin(a);
      const len = Math.hypot(x1-x0, r0-r1);
      m.positions.push([x, r*y, -25+r*z]);
      m.normals.push([(r0-r1)/len, y*(x1-x0)/len, z*(x1-x0)/len]);
      m.uvs.push([i/count, r === r0 && x === x0 ? 0 : 1]);
      m.indices.push([0,0]); m.weights.push([1,0]);
    }
    m.faces.push(ring.map((_, i) => start+i));
  }
}
const glass = mesh("spidercam_glass", MAT_GLASS, []);
const profile = [[18,7],[20,7],[20,7.8],[22,7.8],[22,7],[26,7],[26,7.6],[28,7.6],[28,7],[31,8.5],[34,8.5],[34,7.2],[32,6.6]];
for (let i=1; i<profile.length; i++) lensPart(body, ...profile[i-1], ...profile[i]);
lensPart(glass, 32, 6.6, 32.6, 0);
const tally = mesh("spidercam_tally", MAT_TALLY, [[8, -3, -14, 14, 3, -11]]);

const write = (rel, data) => { const p = path.join(out, rel); fs.mkdirSync(path.dirname(p), { recursive: true }); fs.writeFileSync(p, data); };
write(MAT_BODY, `"Layer0"
{
\t"shader"\t"csgo_complex.vfx"
\t"F_RENDER_BACKFACES"\t"1"
\t"g_flMetalness"\t"0.600"
\t"TextureColor"\t"[0.090000 0.095000 0.105000 0.000000]"
\t"TextureRoughness"\t"[0.350000 0.350000 0.350000 0.000000]"
}
`);
write(MAT_GLASS, `"Layer0"
{
    "shader" "csgo_complex.vfx"
    "F_RENDER_BACKFACES" "1"
    "g_flMetalness" "0.650"
    "TextureColor" "[0.060000 0.145000 0.230000 0.000000]"
    "TextureRoughness" "[0.110000 0.110000 0.110000 0.000000]"
}
`);
write(MAT_TALLY, `"Layer0"
{
\t"shader"\t"csgo_complex.vfx"
\t"F_SELF_ILLUM"\t"1"
\t"F_RENDER_BACKFACES"\t"1"
\t"g_flSelfIllumBrightness"\t"3.000"
\t"g_flSelfIllumAlbedoFactor"\t"1.000"
\t"TextureColor"\t"[1.000000 0.050000 0.030000 0.000000]"
}
`);
const parts = [[body, ""], [tally, "_tally"], [glass, "_glass"]];
for (const [part, suffix] of parts) write(`${MODEL}${suffix}.dmx`, meshDmx(SOURCE, bones, part));
let vmdl = vmdlText(MODEL, "spidercam", [], []);
const node = /\t{5}\{\n\t{6}_class = "RenderMeshFile"[^}]+\},/;
if (!node.test(vmdl)) throw new Error("Missing render mesh template");
vmdl = vmdl.replace(node, template => parts.map(([part, suffix]) =>
  template.replace('name = "spidercam"', `name = "${part.name}"`).replace('.dmx"', `${suffix}.dmx"`)).join("\n"));
vmdl = vmdl.replace(/\t{3}\{\n\t{4}_class = "AnimationList"[\s\S]*?\n\t{3}\},\n/, "");
write(`${MODEL}.vmdl`, vmdl);
console.log(`${MODEL}: ${parts.reduce((sum,[m]) => sum + m.positions.length,0)} vertices`);
