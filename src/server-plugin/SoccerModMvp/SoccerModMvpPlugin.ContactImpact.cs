using CounterStrikeSharp.API;
using CounterStrikeSharp.API.Core;
using CounterStrikeSharp.API.Modules.Utils;
using Microsoft.Extensions.Logging;
using V3 = System.Numerics.Vector3;

namespace SoccerModMvp;
public sealed partial class SoccerModMvpPlugin
{
    private const float BallImpactContactMargin = 8.0f;
    private const double BallImpactFollowUpWindowSeconds = 1.5;
    private const float BallImpactFollowUpPushScale = 0.15f;
    private BallContactMath.Contact? SweepPlayerContact(CCSPlayerPawn pawn, Vector start, Vector end)
    {
        if (pawn.AbsOrigin is not { } origin) return null;
        var mins = pawn.Collision.Mins; var maxs = pawn.Collision.Maxs;
        var height = Math.Max(2, maxs.Z - mins.Z);
        var radius = Math.Clamp(Math.Max(maxs.X - mins.X, maxs.Y - mins.Y) * 0.5f, 1, height * 0.5f);
        var centre = N(origin) + new V3((mins.X + maxs.X) * .5f, (mins.Y + maxs.Y) * .5f, 0);
        return BallContactMath.SweepCapsule(N(start) + N(pawn.AbsVelocity) * Server.TickInterval, N(end),
            centre + V3.UnitZ * (mins.Z + radius), centre + V3.UnitZ * (maxs.Z - radius), radius + BallCollisionRadius);
    }
    // soft: a ball below the impact minimum speed (dial ballImpactSoftMinSpeed)
    // - it rebounds, but the player gets no knockback and no hit feedback.
    private void ApplySweptBallImpact(CPhysicsPropMultiplayer ball, Vector start, Vector end, Vector velocity, bool soft = false)
    {
        var state = State(ball);
        if (state.LastKickTick == Server.TickCount || (KeeperHoldsBall && ball.Index == _ball?.Index)) return;
        var now = Server.TickedTime;
        var incoming = N(velocity);
        // Ignore discontinuities from resets/cannons; one engine tick cannot
        // legitimately traverse more than this at the configured speed limit.
        if (V3.Distance(N(start), N(end)) > _kickMaximumBallSpeed * Server.TickInterval * 2) return;
        CCSPlayerController? first = null;
        BallContactMath.Contact? earliest = null;
        foreach (var player in Utilities.GetPlayers().OrderBy(p => p.Slot))
        {
            if (!IsEligiblePlayer(player) || player.PlayerPawn.Value is not { IsValid: true } pawn
                || pawn.AbsOrigin is not { } origin) continue;
            if (state.Impacts.TryGetValue(pawn.EntityHandle.Raw, out var last) && now - last < BallImpactCooldownSeconds) continue;
            if (soft && state.SoftImpacts.TryGetValue(pawn.EntityHandle.Raw, out var lastSoft) && now - lastSoft < BallImpactCooldownSeconds) continue;
            var mins = pawn.Collision.Mins; var maxs = pawn.Collision.Maxs;
            var height = Math.Max(2, maxs.Z - mins.Z);
            var radius = Math.Clamp(Math.Max(maxs.X - mins.X, maxs.Y - mins.Y) * 0.5f, 1, height * 0.5f);
            var centre = N(origin) + new V3((mins.X + maxs.X) * 0.5f, (mins.Y + maxs.Y) * 0.5f, 0);
            var bottom = centre + V3.UnitZ * (mins.Z + radius);
            var top = centre + V3.UnitZ * (maxs.Z - radius);
            var playerMotion = N(pawn.AbsVelocity) * Server.TickInterval;
            // + BallImpactContactMargin: Rubikon stops the ball AT the player's
            // box (and further out at its corners, up to sqrt(2) x 16 = 22.6u
            // from the centre), then reflects it. The swept centre only grazed
            // radius + ball radius, so most real hits were missed (2026-09-24
            // live: one impact detected in 20 minutes of cannon hits).
            var hit = BallContactMath.SweepCapsule(N(start) + playerMotion, N(end), bottom, top, radius + BallCollisionRadius + BallImpactContactMargin);
            if (hit is not { } contact) continue;
            // Only a real touch of the player box (+2 u) counts; the capsule margin above over-reaches
            // the box faces by 8 u (audit 2026-09-29).
            var reach = new V3(BallCollisionRadius + 2f);
            if (!BallContactMath.SegmentHitsBox(N(start) + playerMotion, N(end), N(origin) + N(mins) - reach, N(origin) + N(maxs) + reach)) continue;
            // Evaluate closing at entry, not at the end of a fast crossing.
            // Both gates exclude an overtaking player chasing an outgoing ball.
            if (V3.Dot(incoming, contact.Normal) >= -1
                || V3.Dot(incoming - N(pawn.AbsVelocity), contact.Normal) >= -1) continue;
            if (earliest is null || contact.Fraction < earliest.Value.Fraction - 1e-5f)
            { earliest = contact; first = player; }
        }
        if (first?.PlayerPawn.Value is not { IsValid: true } firstPawn || earliest is not { } impact) return;
        NewBallContact(ball, rewindTouchSlot: first.Slot);
        var pawnKey = firstPawn.EntityHandle.Raw;
        // 2026-09-24 owner: push once on the hit, then no "steamroller" while
        // the same ball keeps rolling into the player. Touches within the
        // follow-up window of the previous one only nudge (one frame, 15%);
        // continued contact keeps extending the window.
        // A soft contact (ball side only) keeps its own cooldown and neither
        // opens a follow-up window nor cancels a running knockback.
        var followUp = state.Impacts.TryGetValue(pawnKey, out var previousImpact)
            && now - previousImpact < BallImpactFollowUpWindowSeconds;
        var sequence = 0;
        if (soft) state.SoftImpacts[pawnKey] = now;
        else
        {
            state.Impacts[pawnKey] = now;
            sequence = ++_nextPawnImpact;
            _pawnImpacts[pawnKey] = sequence;
        }
        if (CreativeHandling && _trapUntil.TryGetValue(pawnKey, out var expires) && now <= expires)
        {
            // Cushion once, preserving 20% relative momentum. No attachment,
            // ownership lock, secondary-click or sprint input override.
            _trapUntil[pawnKey] = now;
            SetBallVelocity(ball, C(N(firstPawn.AbsVelocity) + (incoming - N(firstPawn.AbsVelocity)) * _trapRetention));
            RecordBallTouchIfMatch(first, ball, end);
            return;
        }
        var (pushDirection, pushAlong) = BallContactMath.ImpactPushAlongNormal(incoming, impact.Normal);
        // Push by the closing speed, not the ball's own speed: a ball catching a runner from
        // behind must not shove him beyond his run speed (audit 2026-09-29).
        var firstVelocity = N(firstPawn.AbsVelocity);
        pushAlong = MathF.Min(pushAlong, MathF.Max(0, (incoming.X - firstVelocity.X) * pushDirection.X + (incoming.Y - firstVelocity.Y) * pushDirection.Y));
        var push = Math.Min(pushAlong * _ballImpactPlayerPushRatio, _ballImpactPlayerPushMax)
            * (followUp ? BallImpactFollowUpPushScale : 1f);
        if (soft) push = 0;
        if (pushAlong > 1 && !soft)
        {
            var direction = new V3(pushDirection.X, pushDirection.Y, 0);
            var target = BallContactMath.ImpactTargetAlong(V3.Dot(N(firstPawn.AbsVelocity), direction), push);
            ApplyBallImpactKnockback(firstPawn, direction.X, direction.Y, target);
            if (!followUp) ScheduleContactKnockback(firstPawn, pawnKey, sequence, direction, target, BallImpactKnockbackReapplyFrames);
        }
        if (!soft) ApplyBallImpactFeedback(first, firstPawn, Math.Max(push, Math.Abs(incoming.Z) * _ballImpactPlayerPushRatio));
        V3 rebound;
        // 2026-09-29 ball feel: the header branch only near the top of the
        // player (dial headerCentreNormalZ, old 0.45), with its own
        // restitution (headerRestitution, old = body restitution) plus the
        // jumping player's upward speed (headerJumpTransfer, old 0), capped.
        if (impact.Normal.Z > _headerCentreNormalZ && incoming.Z < -_ballImpactFallSpeedThreshold)
        {
            var jump = MathF.Max(0, firstVelocity.Z) * _headerJumpTransfer;
            rebound = new(incoming.X * _ballImpactBounceHorizontalRetention, incoming.Y * _ballImpactBounceHorizontalRetention,
                Math.Min(-incoming.Z * _headerRestitution + jump, _ballImpactBounceMaxVertical));
        }
        else if (_ballImpactFriction > 0 || soft)
        {
            // 2026-09-29 ball feel (dial ballImpactFriction): bounce in the
            // player's frame with restitution and Coulomb friction on the
            // tangent; no flat horizontal retention. Soft contacts always use
            // this model (with the dial's friction, 0 = frictionless).
            rebound = BallContactMath.BodyRebound(incoming, firstVelocity, impact.Normal, _ballImpactBounceRestitution, _ballImpactFriction);
            var limit = Math.Min(_kickMaximumBallSpeed, Math.Max(incoming.Length(), firstVelocity.Length()));
            if (rebound.Length() > limit) rebound = V3.Normalize(rebound) * limit;
        }
        else
        {
            // Reflect the closing normal only; retain the tangent and avoid
            // inventing energy on oblique contacts or changing vertical falls
            // into a horizontal push from an arbitrary direction.
            var relative = incoming - N(firstPawn.AbsVelocity);
            var normalSpeed = V3.Dot(relative, impact.Normal);
            rebound = incoming - impact.Normal * normalSpeed * (1 + _ballImpactBounceRestitution);
            rebound.X *= _ballImpactBounceHorizontalRetention;
            rebound.Y *= _ballImpactBounceHorizontalRetention;
            var limit = Math.Min(_kickMaximumBallSpeed, Math.Max(incoming.Length(), N(firstPawn.AbsVelocity).Length()));
            if (rebound.Length() > limit) rebound = V3.Normalize(rebound) * limit;
        }
        ball.AcceptInput("Wake");
        SetBallVelocity(ball, C(rebound));
        RecordBallTouchIfMatch(first, ball, end);
        Logger.LogInformation("[SM2DIAG] swept_ball_impact ball={Ball} slot={Slot} t={Fraction:F3} normal={Normal} incoming={Incoming} rebound={Rebound} push={Push:F0} pushDir={PushDir} soft={Soft}",
            ball.Index, first.Slot, impact.Fraction, impact.Normal, incoming, rebound, push, pushDirection, soft);
    }
    private void RecordBallTouchIfMatch(CCSPlayerController player, CPhysicsPropMultiplayer ball, Vector origin)
    {
        if (ball.Index == _ball?.Index) RecordBallTouch(player, origin);
    }
    private void ScheduleContactKnockback(CCSPlayerPawn pawn, uint key, int sequence, V3 direction, float target, int frames,
        V3? startPosition = null, byte? initialTeam = null)
    {
        if (frames <= 0) return;
        startPosition ??= pawn.AbsOrigin is { } origin ? N(origin) : V3.Zero;
        initialTeam ??= pawn.TeamNum;
        Server.NextFrame(() =>
        {
            if (!pawn.IsValid || pawn.EntityHandle.Raw != key || !IsAlive(pawn) || pawn.TeamNum != initialTeam
                || _pausedBallHandle != 0 || _matchPhase == MatchPhase.Paused
                || !_pawnImpacts.TryGetValue(key, out var active) || active != sequence) return;
            var pulseTarget = BallContactMath.ImpactPulseTarget(target, BallImpactKnockbackReapplyFrames - frames + 1, BallImpactKnockbackReapplyFrames);
            ApplyBallImpactKnockback(pawn, direction.X, direction.Y, pulseTarget);
            if (frames == 1)
            {
                _pawnImpacts.Remove(key);
                if (pawn.AbsOrigin is { } end)
                    Logger.LogInformation("[SM2DIAG] impact_motion pawn={Pawn} target={Target:F1} displacementAlong={Displacement:F1} finalAlong={Final:F1}",
                        pawn.Index, target, V3.Dot(N(end) - startPosition.Value, direction), V3.Dot(N(pawn.AbsVelocity), direction));
            }
            else ScheduleContactKnockback(pawn, key, sequence, direction, target, frames - 1, startPosition, initialTeam);
        });
    }
}
