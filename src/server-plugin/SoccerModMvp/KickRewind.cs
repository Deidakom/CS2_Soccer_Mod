using System.Numerics;

namespace SoccerModMvp;

// Lag-compensated knife contact. A client draws the ball roughly one round
// trip plus interpolation behind the server, so a knife press that looked
// like a clean touch on screen is judged against a ball that has already
// moved on. Every tick keeps a short trail of where each ball was; a press
// that misses the ball's current position may be re-judged against the
// continuous path the ball travelled inside the player's rewind window.
// The kick itself always acts on the live ball: rewinding only decides
// whether the contact counts.
//
// Deliberately conservative: never rewinds past another player's contact or
// any kick, never across a teleport, and never beyond the configured maximum.
// A press that already qualifies at the current position is handled exactly
// as before.
internal readonly record struct BallTrailSegment(Vector3 From, double FromAge, Vector3 To, double ToAge);

internal struct RewindBarrier
{
    private int _globalTick;
    private int _playerTouchTick;
    private int _playerTouchSlot;

    internal static RewindBarrier Empty => new() { _globalTick = -1000, _playerTouchTick = -1000, _playerTouchSlot = -1 };

    // Unconditional barrier: any kick, multi-player contact, pause or reset.
    internal void BlockAll(int tick)
    {
        if (tick > _globalTick) _globalTick = tick;
    }

    // Single-player body push or body impact: blocks every OTHER player from
    // rewinding past this touch, while letting the touching player keep their
    // own lag compensation (dribble kick or body-block reflex click).
    internal void RecordPlayerTouch(int tick, int slot)
    {
        if (slot < 0)
        {
            BlockAll(tick);
            return;
        }
        if (_playerTouchSlot >= 0 && _playerTouchSlot != slot && _playerTouchTick > _globalTick)
        {
            _globalTick = _playerTouchTick;
        }
        if (tick >= _playerTouchTick)
        {
            _playerTouchTick = tick;
            _playerTouchSlot = slot;
        }
    }

    internal void ClearPlayerSlot(int slot)
    {
        if (slot < 0 || _playerTouchSlot != slot) return;
        if (_playerTouchTick > _globalTick) _globalTick = _playerTouchTick;
        _playerTouchSlot = -1;
    }

    internal readonly int CutoffTickFor(int slot) =>
        slot >= 0 && slot == _playerTouchSlot
            ? _globalTick
            : Math.Max(_globalTick, _playerTouchTick);
}

internal sealed class BallTrail
{
    internal const int Capacity = 32; // half a second at 64 tick

    private readonly (int Tick, double Time, Vector3 Origin)[] _samples = new (int, double, Vector3)[Capacity];
    private int _count;
    private int _newest = -1;

    internal int Count => _count;

    internal void Record(int tick, double time, Vector3 origin)
    {
        if (!float.IsFinite(origin.X + origin.Y + origin.Z) || !double.IsFinite(time)) return;
        if (_count > 0)
        {
            var newest = _samples[_newest];
            // Same tick: keep the freshest position. Time running backwards
            // means the entity or the clock was replaced; start over.
            if (tick == newest.Tick) { _samples[_newest] = (tick, time, origin); return; }
            if (tick < newest.Tick || time < newest.Time) Clear();
        }
        _newest = (_newest + 1) % Capacity;
        _samples[_newest] = (tick, time, origin);
        if (_count < Capacity) _count++;
    }

    internal void Clear()
    {
        _count = 0;
        _newest = -1;
    }

    // Positions newest first whose age is within `window` seconds and which
    // were recorded strictly after `contactTick` (a sample taken on the
    // contact tick still shows the ball before that contact moved it),
    // stopping at the first jump that no ball travelling at `maxSpeed` could
    // make between two samples (reset, cannon, placement).
    internal IEnumerable<(Vector3 Origin, double Age)> Rewound(double now, double window, int contactTick, float maxSpeed)
    {
        if (_count == 0 || !(window > 0) || !double.IsFinite(now) || !(maxSpeed > 0)) yield break;
        (int Tick, double Time, Vector3 Origin)? later = null;
        for (var i = 0; i < _count; i++)
        {
            var sample = _samples[(_newest - i + Capacity) % Capacity];
            var age = now - sample.Time;
            if (sample.Tick <= contactTick || age > window + 1e-6) yield break;
            if (later is { } next)
            {
                var elapsed = Math.Max(next.Time - sample.Time, 1e-3);
                if (Vector3.Distance(next.Origin, sample.Origin) > maxSpeed * elapsed * 2 + 1) yield break;
            }
            later = sample;
            if (age >= 0) yield return (sample.Origin, age);
        }
    }

    // Continuous segments newest first covering both the gap from `liveOrigin`
    // to the newest recorded sample (e.g. weapon_fire running before OnTick's
    // RecordBallTrails) and every consecutive pair of valid trail samples.
    // Clamps the final segment at `window`, never crosses `contactTick`, and
    // stops before any teleport jump.
    internal IEnumerable<BallTrailSegment> RewoundSegments(
        Vector3 liveOrigin,
        double now,
        double window,
        int contactTick,
        float maxSpeed)
    {
        if (_count == 0 || !(window > 0) || !double.IsFinite(now) || !(maxSpeed > 0)) yield break;
        var hasLive = float.IsFinite(liveOrigin.X + liveOrigin.Y + liveOrigin.Z);
        (int Tick, double Time, Vector3 Origin)? later = null;
        for (var i = 0; i < _count; i++)
        {
            var sample = _samples[(_newest - i + Capacity) % Capacity];
            if (sample.Tick <= contactTick) yield break;

            var sampleAge = now - sample.Time;
            if (sampleAge < -1e-6) yield break;

            if (later is null)
            {
                if (hasLive)
                {
                    var elapsed = Math.Max(sampleAge, 1e-3);
                    if (Vector3.Distance(liveOrigin, sample.Origin) > maxSpeed * elapsed * 2 + 1) yield break;
                    if (sampleAge > window + 1e-6)
                    {
                        var frac = (float)Math.Clamp(window / Math.Max(sampleAge, 1e-6), 0.0, 1.0);
                        yield return new(liveOrigin, 0.0, Vector3.Lerp(liveOrigin, sample.Origin, frac), window);
                        yield break;
                    }
                    if (sampleAge > 1e-6 || Vector3.DistanceSquared(liveOrigin, sample.Origin) > 1e-6f)
                    {
                        yield return new(liveOrigin, 0.0, sample.Origin, Math.Max(0.0, sampleAge));
                    }
                }
                else if (sampleAge > window + 1e-6)
                {
                    yield break;
                }
                later = sample;
                continue;
            }

            var next = later.Value;
            var stepElapsed = Math.Max(next.Time - sample.Time, 1e-3);
            if (Vector3.Distance(next.Origin, sample.Origin) > maxSpeed * stepElapsed * 2 + 1) yield break;

            var nextAge = Math.Max(0.0, now - next.Time);
            if (nextAge > window + 1e-6) yield break;

            if (sampleAge > window + 1e-6)
            {
                var frac = (float)Math.Clamp((window - nextAge) / Math.Max(sampleAge - nextAge, 1e-6), 0.0, 1.0);
                yield return new(next.Origin, nextAge, Vector3.Lerp(next.Origin, sample.Origin, frac), window);
                yield break;
            }

            yield return new(next.Origin, nextAge, sample.Origin, Math.Max(0.0, sampleAge));
            later = sample;
        }
    }
}

internal static class KickSweep
{
    internal const float CssSlashRange = 48.0f;
    internal const float CssStabRange = 32.0f;
    internal static readonly Vector3 CssHullHalf = new(16.0f, 16.0f, 18.0f);
    private const float GoldenInvPhi = 0.61803398875f;
    private const float GoldenInvPhi2 = 0.38196601125f;

    private static float BoxDistanceSquared(Vector3 p, Vector3 half)
    {
        var dx = MathF.Max(MathF.Abs(p.X) - half.X, 0.0f);
        var dy = MathF.Max(MathF.Abs(p.Y) - half.Y, 0.0f);
        var dz = MathF.Max(MathF.Abs(p.Z) - half.Z, 0.0f);
        return dx * dx + dy * dy + dz * dz;
    }

    // Exact minimum squared distance from `ball` to the swept AABB
    // { eye + forward * t + [-half, +half] : t in [0, range] }.
    // The distance squared is convex and piecewise quadratic with at most 6
    // plane-crossing breakpoints, so sorting <= 8 endpoints/breakpoints and
    // checking each sub-interval vertex is exact and allocation-free.
    internal static float CssBoxDistanceSquared(Vector3 eye, Vector3 forward, Vector3 ball, Vector3 half, float range)
    {
        var b = ball - eye;
        Span<float> bp = stackalloc float[8];
        var n = 0;
        bp[n++] = 0.0f;
        bp[n++] = range;

        static void AddAxis(float ba, float fa, float ha, float range, Span<float> bp, ref int n)
        {
            if (MathF.Abs(fa) <= 1e-6f) return;
            var t1 = (ba - ha) / fa;
            if (t1 > 0.0f && t1 < range) bp[n++] = t1;
            var t2 = (ba + ha) / fa;
            if (t2 > 0.0f && t2 < range) bp[n++] = t2;
        }

        AddAxis(b.X, forward.X, half.X, range, bp, ref n);
        AddAxis(b.Y, forward.Y, half.Y, range, bp, ref n);
        AddAxis(b.Z, forward.Z, half.Z, range, bp, ref n);

        // Insertion sort on <= 8 elements.
        for (var i = 1; i < n; i++)
        {
            var v = bp[i];
            var j = i - 1;
            while (j >= 0 && bp[j] > v) { bp[j + 1] = bp[j]; j--; }
            bp[j + 1] = v;
        }

        var best = BoxDistanceSquared(b, half);
        if (best <= 0.0f) return 0.0f;

        for (var i = 0; i < n; i++)
        {
            var d = BoxDistanceSquared(b - forward * bp[i], half);
            if (d < best) { best = d; if (best <= 0.0f) return 0.0f; }

            if (i + 1 >= n) continue;
            var t0 = bp[i];
            var t1 = bp[i + 1];
            if (t1 - t0 <= 1e-6f) continue;

            var mid = b - forward * (0.5f * (t0 + t1));
            var num = 0.0f;
            var den = 0.0f;
            if (mid.X > half.X) { num += (b.X - half.X) * forward.X; den += forward.X * forward.X; }
            else if (mid.X < -half.X) { num += (b.X + half.X) * forward.X; den += forward.X * forward.X; }
            if (mid.Y > half.Y) { num += (b.Y - half.Y) * forward.Y; den += forward.Y * forward.Y; }
            else if (mid.Y < -half.Y) { num += (b.Y + half.Y) * forward.Y; den += forward.Y * forward.Y; }
            if (mid.Z > half.Z) { num += (b.Z - half.Z) * forward.Z; den += forward.Z * forward.Z; }
            else if (mid.Z < -half.Z) { num += (b.Z + half.Z) * forward.Z; den += forward.Z * forward.Z; }

            if (den > 1e-8f)
            {
                var tStar = Math.Clamp(num / den, t0, t1);
                var dv = BoxDistanceSquared(b - forward * tStar, half);
                if (dv < best) { best = dv; if (best <= 0.0f) return 0.0f; }
            }
        }
        return best;
    }

    internal static bool CssReaches(Vector3 eye, Vector3 forward, Vector3 ball, float radius, bool stab)
    {
        if (!float.IsFinite(ball.X + ball.Y + ball.Z + eye.X + eye.Y + eye.Z + forward.X + forward.Y + forward.Z + radius)
            || radius < 0.0f)
            return false;
        var range = stab ? CssStabRange : CssSlashRange;
        var end = eye + forward * range;
        var pad = CssHullHalf + new Vector3(radius);
        var min = Vector3.Min(eye, end) - pad;
        var max = Vector3.Max(eye, end) + pad;
        if (ball.X < min.X || ball.X > max.X || ball.Y < min.Y || ball.Y > max.Y || ball.Z < min.Z || ball.Z > max.Z)
            return false;
        return CssBoxDistanceSquared(eye, forward, ball, CssHullHalf, range) <= radius * radius;
    }

    // Smallest u in [0, 1] (newest contact along from -> to) where the moving
    // ball sphere touches the swept CS:S knife box, or null on a clean miss.
    // Because g(u) = min_t f(u, t) is convex on [0, 1], golden-section search
    // finds the exact global minimum with zero tunneling, and binary search on
    // [0, uBest] finds the exact newest entry point.
    internal static float? FirstCssSegmentHit(
        Vector3 eye,
        Vector3 forward,
        Vector3 from,
        Vector3 to,
        float radius,
        bool stab)
    {
        if (!float.IsFinite(from.X + from.Y + from.Z + to.X + to.Y + to.Z + radius) || radius < 0.0f)
            return null;
        var range = stab ? CssStabRange : CssSlashRange;
        var end = eye + forward * range;
        var pad = CssHullHalf + new Vector3(radius);
        if (!BallContactMath.SegmentHitsBox(from, to, Vector3.Min(eye, end) - pad, Vector3.Max(eye, end) + pad))
            return null;

        var limit = radius * radius;
        float Eval(float u) => CssBoxDistanceSquared(eye, forward, Vector3.Lerp(from, to, u), CssHullHalf, range);

        if (Eval(0.0f) <= limit) return 0.0f;
        if (Vector3.DistanceSquared(from, to) <= 1e-8f) return null;

        var a = 0.0f;
        var b = 1.0f;
        var c = a + GoldenInvPhi2 * (b - a);
        var d = a + GoldenInvPhi * (b - a);
        var fc = Eval(c);
        var fd = Eval(d);
        for (var i = 0; i < 20; i++)
        {
            if (fc <= fd)
            {
                b = d; d = c; fd = fc;
                c = a + GoldenInvPhi2 * (b - a);
                fc = Eval(c);
            }
            else
            {
                a = c; c = d; fc = fd;
                d = a + GoldenInvPhi * (b - a);
                fd = Eval(d);
            }
        }

        var uBest = fc <= fd ? c : d;
        var fBest = MathF.Min(fc, fd);
        var f1 = Eval(1.0f);
        if (f1 < fBest) { fBest = f1; uBest = 1.0f; }
        if (fBest > limit) return null;

        // Refine to the newest entry point in [0, uBest].
        var lo = 0.0f;
        var hi = uBest;
        for (var i = 0; i < 12; i++)
        {
            var mid = 0.5f * (lo + hi);
            if (Eval(mid) <= limit) hi = mid;
            else lo = mid;
        }
        return hi;
    }

    // Continuous segment check for the reach + aim-cone fallback mode.
    internal static float? FirstConeSegmentHit(
        Vector3 eye,
        Vector3 forward,
        float yawRadians,
        Vector3 from,
        Vector3 to,
        float surfaceReach,
        float radius,
        float coneDegrees)
    {
        if (!float.IsFinite(from.X + from.Y + from.Z + to.X + to.Y + to.Z + surfaceReach + radius + coneDegrees)
            || radius < 0.0f || surfaceReach <= 0.0f)
            return null;

        var maxDist = surfaceReach + radius;
        var seg = to - from;
        var segLenSq = seg.LengthSquared();
        var closestU = segLenSq > 1e-8f ? Math.Clamp(Vector3.Dot(eye - from, seg) / segLenSq, 0.0f, 1.0f) : 0.0f;
        if (Vector3.DistanceSquared(eye, from + seg * closestU) > maxDist * maxDist) return null;

        bool InCone(float u)
        {
            var toBall = from + seg * u - eye;
            var dist = toBall.Length();
            if (!float.IsFinite(dist) || dist <= 0.0001f || dist > maxDist) return false;
            var dot = Vector3.Dot(forward, toBall) / dist;
            return BallContactMath.KickSphereInCone(dot, dist, radius, coneDegrees)
                && BallContactMath.HorizontalKickAim(toBall, yawRadians, radius, coneDegrees);
        }

        if (InCone(0.0f)) return 0.0f;
        if (segLenSq <= 1e-8f) return null;

        var segLen = MathF.Sqrt(segLenSq);
        var steps = Math.Clamp((int)MathF.Ceiling(segLen / MathF.Max(radius * 0.2f, 1.0f)), 1, 64);
        var prevU = 0.0f;
        for (var i = 1; i <= steps; i++)
        {
            var u = (float)i / steps;
            if (!InCone(u)) { prevU = u; continue; }
            var lo = prevU;
            var hi = u;
            for (var r = 0; r < 8; r++)
            {
                var mid = 0.5f * (lo + hi);
                if (InCone(mid)) hi = mid;
                else lo = mid;
            }
            return hi;
        }
        return null;
    }
}

internal static class KickRewind
{
    internal const float DefaultMaximumMilliseconds = 100f;
    internal const float MaximumMilliseconds = 250f;

    // How far behind the server the player saw the ball: the measured round
    // trip plus two ticks of interpolation and command processing, capped by
    // the administrator's maximum. Zero or an invalid maximum disables it.
    internal static double WindowSeconds(float pingMilliseconds, float tickInterval, float maximumMilliseconds)
    {
        if (!float.IsFinite(maximumMilliseconds) || maximumMilliseconds <= 0) return 0;
        var ping = float.IsFinite(pingMilliseconds) ? Math.Clamp(pingMilliseconds, 0, 1000) : 0;
        var tick = float.IsFinite(tickInterval) && tickInterval > 0 ? tickInterval : 1f / 64;
        return Math.Min(Math.Min(maximumMilliseconds, MaximumMilliseconds), ping + 2000 * tick) / 1000.0;
    }
}
