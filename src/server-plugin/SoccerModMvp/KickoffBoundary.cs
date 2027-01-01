using System.Numerics;

namespace SoccerModMvp;
internal static class KickoffBoundary
{
    // Semicircle extends into the receiving team's half, as in SoMoE's
    // wallcircle. Coordinates are relative to the configured ball reset.
    internal static float Edge(float x, float radius)
        => Math.Abs(x) < radius ? -MathF.Sqrt(radius * radius - x * x) : 0;

    internal static (Vector3 Position, Vector3 Velocity, bool Changed) Constrain(
        Vector3 position, Vector3 velocity, Vector3 centre, int kickingHomeSign, bool kickingPlayer, float radius = 252.5f)
    {
        var x = position.X - centre.X;
        var y = (position.Y - centre.Y) * kickingHomeSign;
        var edge = Edge(x, radius);
        var limit = edge + (kickingPlayer ? 16 : -16);
        if (kickingPlayer ? y >= limit : y <= limit) return (position, velocity, false);
        position.Y = centre.Y + limit * kickingHomeSign;
        // Remove only the forbidden normal component; keep running parallel
        // to the boundary and retain jump/fall velocity.
        if (kickingPlayer ? velocity.Y * kickingHomeSign < 0 : velocity.Y * kickingHomeSign > 0) velocity.Y = 0;
        return (position, velocity, true);
    }
}

// Prevents players from jumping onto and walking along the 42u-high pitch
// border ledges (sm2_pitch_boards / toolsinvisible: |X| in [1278,1286],
// |Y| in [128,1666] on the sidelines and |Y| in [1662,1670], |X| <= 1286 on
// the endlines, Z in [-32, +10]). Ground movement is untouched.
internal static class PitchBorderGuard
{
    internal const float SideInnerX = 1278.0f;
    internal const float SideOuterX = 1286.0f;
    internal const float SideGapY = 128.0f;
    internal const float SideMaxY = 1666.0f;
    internal const float EndInnerY = 1662.0f;
    internal const float EndOuterY = 1670.0f;
    internal const float EndMaxX = 1286.0f;
    internal const float PlayerRadius = 16.0f;
    internal const float Clearance = 0.5f;
    internal const float MinZOffset = 36.0f;
    internal const float MaxZOffset = 200.0f;

    internal static (Vector3 Position, Vector3 Velocity, bool Changed) Constrain(
        Vector3 position, Vector3 velocity, float floorZ, bool matchActive)
    {
        if (!float.IsFinite(position.X + position.Y + position.Z + velocity.X + velocity.Y + velocity.Z + floorZ))
            return (position, velocity, false);
        if (position.Z < floorZ + MinZOffset || position.Z > floorZ + MaxZOffset)
            return (position, velocity, false);

        var changed = false;
        var absX = MathF.Abs(position.X);
        var absY = MathF.Abs(position.Y);

        // Side borders (with tunnel gap at |Y| < 128).
        if (absY >= SideGapY - PlayerRadius && absY <= SideMaxY + PlayerRadius
            && absX > SideInnerX - PlayerRadius - 0.1f && absX < SideOuterX + PlayerRadius + 0.1f)
        {
            var sign = position.X >= 0.0f ? 1.0f : -1.0f;
            var midX = 0.5f * (SideInnerX + SideOuterX);
            if (matchActive || absX <= midX)
            {
                position.X = sign * (SideInnerX - PlayerRadius - Clearance);
                if (velocity.X * sign > 0.0f) velocity.X = 0.0f;
            }
            else
            {
                position.X = sign * (SideOuterX + PlayerRadius + Clearance);
                if (velocity.X * sign < 0.0f) velocity.X = 0.0f;
            }
            changed = true;
        }

        // End borders (full width including corners).
        if (absX <= EndMaxX + PlayerRadius
            && absY > EndInnerY - PlayerRadius - 0.1f && absY < EndOuterY + PlayerRadius + 0.1f)
        {
            var sign = position.Y >= 0.0f ? 1.0f : -1.0f;
            var midY = 0.5f * (EndInnerY + EndOuterY);
            if (matchActive || absY <= midY)
            {
                position.Y = sign * (EndInnerY - PlayerRadius - Clearance);
                if (velocity.Y * sign > 0.0f) velocity.Y = 0.0f;
            }
            else
            {
                position.Y = sign * (EndOuterY + PlayerRadius + Clearance);
                if (velocity.Y * sign < 0.0f) velocity.Y = 0.0f;
            }
            changed = true;
        }

        return (position, velocity, changed);
    }
}
