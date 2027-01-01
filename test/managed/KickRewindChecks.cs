using System.Numerics;
using SoccerModMvp;

internal static class KickRewindChecks
{
    internal static void Run()
    {
        static void Check(bool condition, string why) { if (!condition) throw new Exception(why); }
        const float tick = 1f / 64;

        // Window: round trip plus two ticks, capped by the dial, 0 = off.
        Check(KickRewind.WindowSeconds(40, tick, 0) == 0 && KickRewind.WindowSeconds(40, tick, float.NaN) == 0
            && KickRewind.WindowSeconds(40, tick, -10) == 0, "Zero, negative or invalid maximum disables lag compensation.");
        Check(Math.Abs(KickRewind.WindowSeconds(40, tick, 100) - 0.07125) < 1e-6, "Ping plus two ticks of interpolation.");
        Check(Math.Abs(KickRewind.WindowSeconds(200, tick, 100) - 0.1) < 1e-6, "High ping is capped by the configured maximum.");
        Check(Math.Abs(KickRewind.WindowSeconds(float.NaN, tick, 100) - 0.03125) < 1e-6
            && Math.Abs(KickRewind.WindowSeconds(-50, tick, 100) - 0.03125) < 1e-6, "Unknown ping falls back to interpolation only.");
        Check(Math.Abs(KickRewind.WindowSeconds(900, tick, 5000) - KickRewind.MaximumMilliseconds / 1000.0) < 1e-6,
            "A hand-edited maximum cannot exceed the supported rewind.");

        // A ball passing a standing player at 800 u/s, 40 units to the side.
        var eye = new Vector3(0, 0, 64);
        const float reach = 81.5f + 18.805f;
        bool Reachable(Vector3 ball) => Vector3.Distance(eye, ball) <= reach;
        BallTrail Passing(int ticks, float startX, float perTick)
        {
            var trail = new BallTrail();
            for (var t = 0; t < ticks; t++) trail.Record(t, t * tick, new(startX + t * perTick, 40, 18.8f));
            return trail;
        }
        var passing = Passing(27, -205, 12.5f); // newest sample at x = 120, already beyond reach
        var now = 26 * tick;
        Check(!Reachable(new(120, 40, 18.8f)), "Scenario: the live ball has already left the knife's reach.");
        (Vector3 Origin, double Age)? FirstReachable(double window, int contactTick) =>
            passing.Rewound(now, window, contactTick, 3500).Select(s => ((Vector3, double)?)s).FirstOrDefault(s => Reachable(s!.Value.Item1));
        var seen = FirstReachable(KickRewind.WindowSeconds(50, tick, 100), -1000);
        Check(seen is { } hit && Math.Abs(hit.Age - 4 * tick) < 1e-6 && Math.Abs(hit.Origin.X - 70) < 1e-3,
            "A 50 ms player is judged against the newest position they saw inside reach.");
        Check(FirstReachable(KickRewind.WindowSeconds(0, tick, 100), -1000) is null,
            "A LAN player gains no extra reach from interpolation alone.");
        Check(FirstReachable(KickRewind.WindowSeconds(50, tick, 0), -1000) is null, "Disabled lag compensation never rewinds.");
        Check(FirstReachable(KickRewind.WindowSeconds(50, tick, 100), 23) is null,
            "Another contact three ticks ago blocks rewinding to the ball before it.");
        Check(FirstReachable(KickRewind.WindowSeconds(50, tick, 100), 21) is { } afterContact && Math.Abs(afterContact.Age - 4 * tick) < 1e-6,
            "Positions recorded after the last contact remain claimable.");

        // Newest first, bounded by the window, never older than the contact tick.
        var ages = passing.Rewound(now, 0.05, -1000, 3500).Select(s => s.Age).ToArray();
        Check(ages.Length == 4 && ages.Zip(ages.Skip(1)).All(p => p.First < p.Second), "Rewind yields newest first inside the window.");
        Check(passing.Rewound(now, 1, 24, 3500).Count() == 2, "Samples on or before the contact tick are excluded.");

        // Teleports (reset, cannon, placement) end the trail.
        var teleported = new BallTrail();
        for (var t = 0; t < 10; t++) teleported.Record(t, t * tick, new(t < 6 ? t * 10 : 900 + t * 10, 0, 18.8f));
        Check(teleported.Rewound(9 * tick, 1, -1000, 3500).Count() == 4, "A jump no ball could make stops the rewind.");

        // Bookkeeping: same tick overwrites, clock reversal restarts, capacity bounds.
        var trail = new BallTrail();
        trail.Record(5, 5 * tick, new(1, 0, 0));
        trail.Record(5, 5 * tick, new(2, 0, 0));
        Check(trail.Count == 1 && trail.Rewound(5 * tick, 1, -1000, 3500).Single().Origin.X == 2, "A tick keeps one freshest sample.");
        trail.Record(3, 3 * tick, new(3, 0, 0));
        Check(trail.Count == 1 && trail.Rewound(3 * tick, 1, -1000, 3500).Single().Origin.X == 3, "A replaced entity/clock starts a new trail.");
        trail.Record(4, 4 * tick, new(float.NaN, 0, 0));
        Check(trail.Count == 1, "Invalid positions are never recorded.");
        for (var t = 10; t < 200; t++) trail.Record(t, t * tick, new(t, 0, 0));
        Check(trail.Count == BallTrail.Capacity && trail.Rewound(199 * tick, 10, -1000, 3500).Count() == BallTrail.Capacity,
            "The trail is bounded to its fixed capacity.");
        Check(!trail.Rewound(199 * tick, 0, -1000, 3500).Any() && !new BallTrail().Rewound(0, 1, -1000, 3500).Any(),
            "Zero window and empty trail yield nothing.");
        trail.Clear();
        Check(trail.Count == 0 && !trail.Rewound(199 * tick, 1, -1000, 3500).Any(), "Clearing forgets every sample.");

        // Simultaneous body pushes: the outcome must not depend on slot numbers.
        var inherited = new Vector3(20, -10, 5);
        var a = new Vector3(200, 0, 0);
        var b = new Vector3(-150, 60, 0);
        Check(BallContactMath.CombinePushes(inherited, new[] { (1, a), (9, b) })
            == BallContactMath.CombinePushes(inherited, new[] { (9, a), (1, b) }),
            "The higher slot must not win a two-player body duel.");
        var single = BallContactMath.CombinePushes(inherited, new[] { (4, a) });
        Check(Vector3.Distance(single, inherited + a) < 1e-4f, "A lone pusher keeps exactly its own push.");

        // Exact CS:S swept-box distance agrees with fine walk (and catches sub-0.5u grazes).
        {
            var rng = new Random(20261231);
            const float r = 15.0f;
            for (var i = 0; i < 400; i++)
            {
                var e = new Vector3((float)(rng.NextDouble() * 40 - 20), (float)(rng.NextDouble() * 40 - 20), 64);
                var yaw = (float)(rng.NextDouble() * Math.PI * 2);
                var pitch = (float)((rng.NextDouble() - 0.5) * 1.4);
                var fwd = Vector3.Normalize(new Vector3(MathF.Cos(pitch) * MathF.Cos(yaw), MathF.Cos(pitch) * MathF.Sin(yaw), -MathF.Sin(pitch)));
                var stab = (i & 1) == 1;
                var range = stab ? KickSweep.CssStabRange : KickSweep.CssSlashRange;
                var ballPos = e + fwd * (float)(rng.NextDouble() * 75 - 10)
                    + new Vector3((float)(rng.NextDouble() * 70 - 35), (float)(rng.NextDouble() * 70 - 35), (float)(rng.NextDouble() * 70 - 35));
                var exact = KickSweep.CssBoxDistanceSquared(e, fwd, ballPos, KickSweep.CssHullHalf, range);
                var walkBest = float.MaxValue;
                for (var t = 0.0f; t <= range; t += 0.25f)
                {
                    var d = ballPos - (e + fwd * t);
                    var dx = MathF.Max(MathF.Abs(d.X) - KickSweep.CssHullHalf.X, 0f);
                    var dy = MathF.Max(MathF.Abs(d.Y) - KickSweep.CssHullHalf.Y, 0f);
                    var dz = MathF.Max(MathF.Abs(d.Z) - KickSweep.CssHullHalf.Z, 0f);
                    walkBest = MathF.Min(walkBest, dx * dx + dy * dy + dz * dz);
                }
                Check(exact <= walkBest + 1e-3f && MathF.Abs(MathF.Sqrt(exact) - MathF.Sqrt(walkBest)) < 0.26f,
                    $"Exact CS:S box distance diverged from walk: exact={exact}, walk={walkBest}");
                Check(KickSweep.CssReaches(e, fwd, ballPos, r, stab) == (exact <= r * r),
                    "CssReaches must match exact box distance threshold.");
            }
        }

        // Fast cross-pass tunneling: both discrete tick samples miss the CS:S knife box,
        // while continuous segment sweeping catches the exact newest crossing point.
        {
            var e = new Vector3(0, 0, 64);
            var fwd = new Vector3(1, 0, 0);
            const float r = 15.0f;
            // Looking +X, knife box X spans [-16, 48+16] = [-16, 64] and Y spans [-16, 16];
            // with radius 15 at X = 60, the box touches |Y| <= 16 + sqrt(15^2 - 0) = 31 (Wait: X=60 is inside [0,64]!).
            // Put ball crossing at X = 77 (13 u past box front 64): valid |Y| <= 16 + sqrt(15^2 - 13^2) = 23.48 u.
            // Moving along Y at 3200 u/s = 50 u/tick: sample0 at Y=+26 (miss), sample1 at Y=-24 (miss).
            var sNew = new Vector3(77, 26, 64);
            var sOld = new Vector3(77, -24, 64);
            Check(!KickSweep.CssReaches(e, fwd, sNew, r, false) && !KickSweep.CssReaches(e, fwd, sOld, r, false),
                "Scenario: both discrete tick samples of the fast cross-pass lie outside the CS:S box.");
            var hitU = KickSweep.FirstCssSegmentHit(e, fwd, sNew, sOld, r, false);
            Check(hitU is { } u && u > 0.04f && u < 0.07f,
                $"Continuous sweep must catch the newest entry on a fast cross-pass (got {hitU}).");
            var hitPos = Vector3.Lerp(sNew, sOld, hitU!.Value);
            Check(KickSweep.CssReaches(e, fwd, hitPos, r, false), "Returned swept contact point must lie inside the CS:S hit volume.");

            // Near miss: crossing 2 u outside the box must NOT hit.
            var missNew = new Vector3(81, 26, 64);
            var missOld = new Vector3(81, -24, 64);
            Check(KickSweep.FirstCssSegmentHit(e, fwd, missNew, missOld, r, false) is null,
                "A fast cross-pass passing outside the CS:S box must remain a clean miss.");

            // Cone mode continuous sweep catches a fast cross-pass that misses both endpoints.
            var coneHit = KickSweep.FirstConeSegmentHit(e, fwd, 0f, new(50, 60, 64), new(50, -60, 64), 65f, r, 25f);
            Check(coneHit is { } cu && cu > 0.1f && cu < 0.4f, "Cone mode sweep must catch fast cross-passes without tunneling.");
            Check(KickSweep.FirstConeSegmentHit(e, fwd, 0f, new(120, 45, 64), new(120, -45, 64), 65f, r, 25f) is null,
                "Cone mode sweep must reject out-of-reach segments.");
        }

        // RewoundSegments: bridges liveOrigin -> newest sample, clamps at window, stops at contactTick and teleports.
        {
            var fast = new BallTrail();
            fast.Record(10, 10 * tick, new(77, -24, 64));
            fast.Record(11, 11 * tick, new(77, 26, 64));
            // Live ball at tick 12 (weapon_fire before RecordBallTrails) moved to Y = 76.
            var live = new Vector3(77, 76, 64);
            var segs = fast.RewoundSegments(live, 12 * tick, 0.04, -1000, 3500).ToList();
            Check(segs.Count == 2 && segs[0].From == live && segs[0].To == new Vector3(77, 26, 64)
                && segs[1].From == new Vector3(77, 26, 64) && segs[1].To == new Vector3(77, -24, 64),
                "RewoundSegments must cover the live-to-trail gap and consecutive trail pairs newest first.");
            // Window clamp: 20 ms window stops partway through the second segment.
            var clamped = fast.RewoundSegments(live, 12 * tick, 0.02, -1000, 3500).ToList();
            Check(clamped.Count == 2 && Math.Abs(clamped[1].ToAge - 0.02) < 1e-6 && clamped[1].To.Y > 10f,
                "RewoundSegments must clamp segments to the exact rewind window.");
            // Contact tick blocks rewinding into or past tick 11.
            Check(!fast.RewoundSegments(live, 12 * tick, 0.1, 11, 3500).Any(),
                "RewoundSegments must never sweep into a blocked contact tick.");
            // Teleport between newest sample and live stops rewind immediately.
            Check(!fast.RewoundSegments(new(900, 0, 64), 12 * tick, 0.1, -1000, 3500).Any(),
                "RewoundSegments must not sweep across a teleport to the live position.");
        }

        // RewindBarrier: own solo dribble/body touch keeps own rewind, blocks others; kicks/multi-push block everyone.
        {
            var barrier = RewindBarrier.Empty;
            Check(barrier.CutoffTickFor(3) == -1000 && barrier.CutoffTickFor(7) == -1000, "Empty barrier blocks nothing.");
            barrier.RecordPlayerTouch(50, 3);
            barrier.RecordPlayerTouch(52, 3);
            Check(barrier.CutoffTickFor(3) == -1000 && barrier.CutoffTickFor(7) == 52,
                "Solo dribble/body touch must preserve the touching player's own rewind while blocking others.");
            barrier.RecordPlayerTouch(55, 7);
            Check(barrier.CutoffTickFor(7) == 52 && barrier.CutoffTickFor(3) == 55 && barrier.CutoffTickFor(9) == 55,
                "A second player's touch promotes the previous player's touch to global so neither can rewind past the other.");
            barrier.BlockAll(60);
            Check(barrier.CutoffTickFor(7) == 60 && barrier.CutoffTickFor(3) == 60,
                "A kick or multi-player contact blocks every player's rewind.");
            barrier.RecordPlayerTouch(65, 3);
            Check(barrier.CutoffTickFor(3) == 60 && barrier.CutoffTickFor(7) == 65,
                "A later own touch never relaxes an earlier global kick barrier.");
            barrier.ClearPlayerSlot(3);
            Check(barrier.CutoffTickFor(3) == 65 && barrier.CutoffTickFor(7) == 65,
                "A departing player's slot must not pass its own-touch exemption to the next player in that slot.");
        }
        // PitchBorderGuard: blocks jumping onto/walking on sidelines, endlines and corners,
        // leaves ground movement, in-pitch jumps, and warmup tunnel/surround walking untouched.
        {
            const float floorZ = -32.0f;
            // Ground running right against sideline: untouched.
            Check(!PitchBorderGuard.Constrain(new(1262f, 500f, floorZ), new(250f, 0f, 0f), floorZ, false).Changed,
                "Running along the sideline on the grass must never be teleported.");
            // Jumping onto side border top (Z = +10, X = 1270): pushed back inside pitch, outward vx cleared, vz kept.
            var side = PitchBorderGuard.Constrain(new(1270f, 500f, 10f), new(180f, 90f, -40f), floorZ, false);
            Check(side.Changed && side.Position.X == 1261.5f && side.Velocity.X == 0f && side.Velocity.Y == 90f && side.Velocity.Z == -40f,
                "Jumping onto the side pitch border must slide the player back onto the pitch.");
            // Jumping onto end border top (Z = +10, Y = -1655): pushed back inside pitch.
            var end = PitchBorderGuard.Constrain(new(200f, -1655f, 10f), new(40f, -200f, 10f), floorZ, true);
            Check(end.Changed && end.Position.Y == -1645.5f && end.Velocity.Y == 0f && end.Velocity.X == 40f,
                "Jumping onto the end pitch border must slide the player back onto the pitch.");
            // Corner jump: both X and Y pushed clear of the border.
            var corner = PitchBorderGuard.Constrain(new(-1272f, 1656f, 12f), new(-100f, 100f, 0f), floorZ, false);
            Check(corner.Changed && corner.Position.X == -1261.5f && corner.Position.Y == 1645.5f && corner.Velocity.X == 0f && corner.Velocity.Y == 0f,
                "Corner border jumps must clear both side and end ledges.");
            // Midfield tunnel opening (|Y| < 112) outside a match: untouched.
            Check(!PitchBorderGuard.Constrain(new(1275f, 0f, 10f), new(100f, 0f, 0f), floorZ, false).Changed,
                "The midfield tunnel opening has no border and must remain passable outside a match.");
            // Outside surround (|X| = 1350) outside a match: untouched.
            Check(!PitchBorderGuard.Constrain(new(1350f, 500f, 10f), new(0f, 100f, 0f), floorZ, false).Changed,
                "Players already outside the stadium surround must not be pulled back through the wall.");
            // Straight vertical jump inside pitch (X = 1260): untouched.
            Check(!PitchBorderGuard.Constrain(new(1260f, 500f, 15f), new(0f, 0f, 120f), floorZ, true).Changed,
                "Jumping cleanly inside the pitch near the border must remain untouched.");
        }
        Console.WriteLine("Kick lag compensation, continuous sweep, rewind barrier, pitch border guard and fair body-push checks passed (41 scenarios).");
    }
}
