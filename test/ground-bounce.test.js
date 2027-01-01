import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const read = (name) => fs.readFileSync(path.join(root, 'src/server-plugin/SoccerModMvp', name), 'utf8');

test('ground bounce runs every tick in every handling profile, only on the pitch', () => {
  const main = read('SoccerModMvpPlugin.cs');
  assert.match(main, /TryApplyWallAssist\(_derivedBallVelocity, now\);\s*\}\s*TryApplyGroundBounce\(_ball, origin, _derivedBallVelocity, now\);/);
  // 2026-09-25: training and cannon balls bounce like the match ball.
  assert.ok(read('SoccerModMvpPlugin.Training.cs').includes('TryApplyGroundBounce(training.Entity, origin, training.DerivedVelocity, now);'));
  assert.ok(read('SoccerModMvpPlugin.GroundBounce.cs').includes('var bounce = State(ball);'), 'per-ball bounce state');
  const bounce = read('SoccerModMvpPlugin.GroundBounce.cs');
  assert.match(bounce, /DefaultGroundBounceRestitution = 0\.45f/);
  assert.match(bounce, /origin\.Z > PitchFloorZ \+ BallCollisionRadius \+ GroundBounceGroundTolerance/);
  assert.match(bounce, /KnifeKickOwnsTick\(ball\)/);
  assert.match(bounce, /var bounced = new Vector\(current\.X \* planarScale, current\.Y \* planarScale, rebound\);\s*ball\.Teleport\(velocity: bounced\);\s*SyncSampledBallVelocity\(ball, bounced\)/);
  assert.match(bounce, /GroundBounceMinimumImpact = 80\.0f/);
  assert.match(bounce, /DefaultGroundBounceGrip = 0\.25f/);
  assert.match(bounce, /GroundBouncePlanarScale\(planarSpeed, -impact, rebound, _groundBounceGrip, firstBounce\)/);
});

test('ground bounce is a persisted Ball menu dial', () => {
  assert.match(read('SoccerModMvpPlugin.BallWorkbench.cs'), /new\("groundBounceRestitution", "Engine physics"/);
  const config = read('SoccerModMvpPlugin.Config.cs');
  assert.match(config, /public float\? GroundBounceRestitution \{ get; set; \}/);
  assert.match(config, /GroundBounceRestitution = _groundBounceRestitution,/);
});

test('net suppression and animation history follow a single ball across entity slot reuse', () => {
  const net = read('SoccerModMvpPlugin.NetPocket.cs');
  const anim = read('SoccerModMvpPlugin.DynamicNet.cs');
  assert.ok(net.includes('State(ball).NetBusyUntil') && net.includes('contact.NetBusyUntil = Server.TickedTime + 0.4'));
  for (const part of ['GroundBounce', 'BallHandling'])
    assert.ok(read('SoccerModMvpPlugin.' + part + '.cs').includes('NetPocketBusy(ball)'));
  assert.ok(anim.includes('_netBallTracks.TryGetValue(ball.EntityHandle.Raw'));
  assert.ok(anim.includes('_netPocketEntered[g].Add(b.Ball.EntityHandle.Raw)'));
  assert.ok(net.includes('set.Contains(pawn.EntityHandle.Raw)'));
  assert.ok(anim.includes('foreach (var set in _netPocketEntered) set.Clear()'));
});
