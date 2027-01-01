import test from "node:test";
import assert from "node:assert/strict";
import {crowdMotion, COLUMNS, SECTION_STEP} from "../tools/arena/lib/crowd-motion.mjs";

test('Arena supporters keep feet above treads and return to the same loop pose', () => {
  for (const clip of ['idle','cheer','goal_red','goal_blue']) {
    const n = clip === 'cheer' ? 30 : 60;
    for (const phase of [.04,.21,.4,.69,.97]) for (let group=0; group<3; group++) for (let set=0; set<3; set++) {
      const sample = f => crowdMotion(clip,f/30,group,set,11,phase,[.6,.8]);
      const first=sample(0), last=sample(n);
      assert.ok(first.every((v,i)=>Math.abs(v-last[i])<1e-6));
      const heights=Array.from({length:n},(_,i)=>sample(i)[2]);
      assert.ok(Math.min(...heights)>=0 && Math.max(...heights)<=18);
      const team = group === 2 ? set-1 : group;
      if (clip.startsWith('goal_') && team>=0) {
        const winner = clip==='goal_red' ? 0 : 1;
        assert.ok(team===winner ? Math.max(...heights)>11 : Math.max(...heights)<1);
      }
    }
  }
});

test('Mexican wave passes through all four stands with continuous crest timing', () => {
  let previous;
  for(let section=0;section<4;section++) for(let c=0;c<COLUMNS;c++){
    const heights=Array.from({length:61},(_,i)=>crowdMotion('wave',i/30,0,1,c,.5,[1,0])[2]);
    assert.ok(heights[0]<1e-7 && heights.at(-1)<1e-7);
    const crest=section*SECTION_STEP+heights.indexOf(Math.max(...heights))/30;
    if(previous!==undefined) assert.ok(crest>previous && crest-previous<.08);
    previous=crest;
  }
});
