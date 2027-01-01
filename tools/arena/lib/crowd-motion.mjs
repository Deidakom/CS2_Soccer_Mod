// Local offsets in Hammer units. Surface contact between jumps, even on loop boundaries.
export const COLUMNS = 24;
export const SECTION_STEP = 1.5;
const tau = 2 * Math.PI;
function jump(t, phase, frequency, air, height) {
  const x = ((t * frequency + phase) % 1) / air;
  return x < 1 ? 4 * x * (1 - x) * height : 0;
}

// group 0/1 = ends with three interleaved cohorts, 2 = mixed stand with
// set 0 neutral, 1 red, 2 blue. Phase is deterministic and specific to a bone.
export function crowdMotion(clip, t, group, set, column, phase, tangent) {
  const own = group === 2 ? set - 1 : group;
  const scoring = clip === "goal_red" ? 0 : clip === "goal_blue" ? 1 : -1;
  const sway = Math.sin(tau * (phase + t * (phase < .5 ? .5 : 1)));
  const lift = .36 * (1 + Math.cos(tau * (phase + t)));
  let side = .85 * sway, z = lift;
  if (clip === "wave") {
    // At 30 fps the final column crests just before column 0 of the next section.
    const centre = .25 + (column + .5) * SECTION_STEP / COLUMNS + (phase - .5) * .065;
    const distance = Math.min(1, Math.abs(t - centre) / .24);
    z = (17 + 4 * phase) * Math.cos(distance * Math.PI / 2) ** 2;
    side = 0;
  } else if (scoring >= 0 && own === scoring) {
    z = jump(t, phase, phase < .35 ? 1.5 : 2, .75, 12 + 6 * phase);
    side *= 1.6;
  } else if (clip === "cheer" || (scoring >= 0 && own < 0)) {
    z = jump(t, phase, phase < .28 ? 1 : 2, .62, 5 + 5 * phase);
    side = .8 * Math.sin(tau * (phase + t));
  }
  return [side * tangent[0], side * tangent[1], z];
}
