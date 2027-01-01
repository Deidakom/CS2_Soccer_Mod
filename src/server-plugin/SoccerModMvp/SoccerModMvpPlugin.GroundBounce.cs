using CounterStrikeSharp.API;
using CounterStrikeSharp.API.Core;
using CounterStrikeSharp.API.Modules.Utils;
using Microsoft.Extensions.Logging;
using V3 = System.Numerics.Vector3;

namespace SoccerModMvp;

// 2026-09-24 owner request: a more realistic, not over-the-top bounce. The
// pitch rebound comes from the compiled model's surface property only (the
// entity elasticity is inert, measured 2026-08-29), and it is far below a real
// football: CS:S measured ~0.17 of the impact speed. On natural grass a match
// ball keeps about 55-65% (FIFA turf test: 2 m drop -> 60-85 cm rebound).
// So when the ball lands on the pitch hard enough, the upward speed is raised
// to GroundBounceRestitution x impact speed (a little less for hard landings,
// a little more for soft ones), and grass grip takes forward speed in
// proportion to how hard it landed (BallContactMath.GroundBouncePlanarScale).
// Spin and every other bounce stay Rubikon's. Each bounce is smaller than the
// last, and landings below the minimum impact speed are left alone, so the
// ball still settles. 0 turns the assist off. Runs in every handling profile.
// 2026-09-24 second pass (owner: "a bit more realistic"): speed-dependent
// restitution, grass grip, minimum impact 120 -> 80 u/s so the last small
// bounces fade instead of stopping dead.
public sealed partial class SoccerModMvpPlugin
{
    private const float DefaultGroundBounceRestitution = 0.45f;
    private const float GroundBounceMinimumImpact = 80.0f;
    private const float DefaultGroundBounceGrip = 0.25f;
    // A new flight: the first bounce after a kick, or after 1.5 s without one.
    private const double GroundBounceSequenceGapSeconds = 1.5;
    private const float GroundBounceGroundTolerance = 4.0f;
    private const double GroundBounceCooldownSeconds = 0.10;
    private const int GroundBounceHistoryTicks = 4;

    private float _groundBounceRestitution = DefaultGroundBounceRestitution;
    private float _groundBounceGrip = DefaultGroundBounceGrip;
    // Every playable ball: the match ball from its own sampler, training and
    // cannon balls from UpdateTrainingBallMotion (2026-09-25 owner: spawned
    // balls must behave 1:1 like the match ball).
    private void TryApplyGroundBounce(CPhysicsPropMultiplayer? ball, Vector origin, Vector current, double now)
    {
        if (ball is not { IsValid: true }) return;
        if (NetPocketBusy(ball)) return; // the net pocket moves the ball (NetPocket.cs)
        var bounce = State(ball);
        bounce.RecentVerticalSpeeds.Enqueue(current.Z);
        while (bounce.RecentVerticalSpeeds.Count > GroundBounceHistoryTicks) bounce.RecentVerticalSpeeds.Dequeue();

        if (_groundBounceRestitution <= 0.0f
            || now - bounce.LastGroundBounceTime < GroundBounceCooldownSeconds
            || _pausedBallHandle != 0 || _matchPhase == MatchPhase.Paused
            || KnifeKickOwnsTick(ball)
            || origin.Z > PitchFloorZ + BallCollisionRadius + GroundBounceGroundTolerance)
        {
            return;
        }

        var impact = bounce.RecentVerticalSpeeds.Min();
        if (BallContactMath.GroundBounceVertical(impact, current.Z, _groundBounceRestitution, GroundBounceMinimumImpact) is not { } rebound)
        {
            return;
        }

        var planarSpeed = MathF.Sqrt(current.X * current.X + current.Y * current.Y);
        var firstBounce = bounce.LastKickTick != bounce.LastGroundBounceKickTick
            || now - bounce.LastGroundBounceTime > GroundBounceSequenceGapSeconds;
        bounce.LastGroundBounceKickTick = bounce.LastKickTick;
        var planarScale = BallContactMath.GroundBouncePlanarScale(planarSpeed, -impact, rebound, _groundBounceGrip, firstBounce);
        var bounced = new Vector(current.X * planarScale, current.Y * planarScale, rebound);
        ball.Teleport(velocity: bounced);
        SyncSampledBallVelocity(ball, bounced);
        bounce.LastGroundBounceTime = now;
        bounce.RecentVerticalSpeeds.Clear();
        Logger.LogInformation(
            "[SM2DIAG] ground_bounce impact={Impact:F1} engineRebound={Engine:F1} rebound={Rebound:F1} restitution={Restitution:F2} planar={Planar:F1} planarKept={Kept:F2} first={First}",
            impact, current.Z, rebound, _groundBounceRestitution, planarSpeed, planarScale, firstBounce);
    }

    // Audit 2026-09-29: a plugin velocity write must also reach the sampled velocity
    // (_derivedBallVelocity / training.DerivedVelocity). Otherwise a handler later in the
    // same tick (body push, player impact) rebuilds from the stale pre-write sample and
    // silently undoes it - e.g. walking into a bouncing ball killed the bounce. Landing.cs
    // already does this.
    private void SyncSampledBallVelocity(CPhysicsPropMultiplayer ball, Vector velocity)
    {
        if (_ball is { IsValid: true } && ball.Index == _ball.Index) _derivedBallVelocity = new Vector(velocity.X, velocity.Y, velocity.Z);
        else if (_trainingBalls.TryGetValue(ball.Index, out var training)) training.DerivedVelocity = new Vector(velocity.X, velocity.Y, velocity.Z);
    }

    // 2026-10-18: every per-tick ball velocity write goes through here, so the next handler
    // in the same tick (push, impact, rolling, aero) builds on it instead of the stale sample.
    private void SetBallVelocity(CPhysicsPropMultiplayer ball, Vector velocity)
    {
        ball.Teleport(velocity: velocity);
        SyncSampledBallVelocity(ball, velocity);
    }

    // A position correction (ball-ball separation) must move the motion history with the
    // ball, or the next tick reads the jump as speed (up to ~500 u/s of fake velocity).
    private void ShiftBallMotionHistory(CPhysicsPropMultiplayer ball, V3 offset)
    {
        static Vector? Shift(Vector? v, V3 d) => v is null ? null : new Vector(v.X + d.X, v.Y + d.Y, v.Z + d.Z);
        if (_ball is { IsValid: true } && ball.Index == _ball.Index)
        {
            _previousBallOrigin = Shift(_previousBallOrigin, offset);
            _previousBallImpactOrigin = Shift(_previousBallImpactOrigin, offset);
        }
        else if (_trainingBalls.TryGetValue(ball.Index, out var training))
        {
            training.PreviousOrigin = Shift(training.PreviousOrigin, offset);
            training.PreviousImpactOrigin = Shift(training.PreviousImpactOrigin, offset);
        }
    }
}
