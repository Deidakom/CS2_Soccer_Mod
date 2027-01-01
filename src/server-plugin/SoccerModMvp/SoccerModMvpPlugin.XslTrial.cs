using CounterStrikeSharp.API.Core;
using CounterStrikeSharp.API.Modules.Commands;

namespace SoccerModMvp;

public sealed partial class SoccerModMvpPlugin
{
    private const string XslBackup = "soccermod_before_xsl_b1_v1.json";

    // Trial v1. Only touch these numeric dials. Leave the engine, optional
    // assists, map, sound and the administrator's other settings alone.
    private static readonly Dictionary<string, float> XslValues = new()
    {
        ["ballPushTransferRatio"] = CssPushbackTransferRatio,
        ["ballPushPlayerSlowdown"] = CssPushbackPlayerSlowdown,
        ["ballPushMinSpeed"] = 40f,
        ["ballPushSmoothStart"] = 1f,
        ["ballPushApproachTicks"] = 2f,
        ["ballPushMaxSpeed"] = DefaultBallPushMaxSpeed,
        ["ballImpactPlayerPushRatio"] = .50f,
        ["kickCssHitArea"] = 1f,
        ["kickOnKnifeFire"] = 1f,
        ["kickLeadMaxMs"] = 0f,
        ["kickCssLaunchAngles"] = 1f,
        ["kickGroundLiftKeep"] = 0f,
        ["kickIncomingAbsorb"] = 1f,
        ["kickDuelWindowSeconds"] = .05f,
        ["kickAirborneDeltaScale"] = 1f,
        ["rollDecayPerSecond"] = .55f,
        ["rollResistance"] = 6f,
        ["groundBounceRestitution"] = .17f,
        ["wallAssistMinimumNormalRetention"] = .18f,
        ["wallAssistConversionRatio"] = .129f,
        ["ballSize"] = CssBallRadius / DefaultBallCollisionRadius,
    };

    private void OnXslTrial(CCSPlayerController? player, CommandInfo command)
    {
        if (!RequireServerConsole(player, command)) return;
        var action = command.ArgCount == 1 ? "status" : command.GetArg(1).ToLowerInvariant();
        if (command.ArgCount > 2 || action is not ("status" or "apply" or "restore"))
        {
            command.ReplyToCommand("[SM] css_sm2ball_xsl status|apply|restore");
            return;
        }
        var blocked = CssBallActive || CssBallWanted || FootballMode;
        if (action == "status")
        {
            var current = CaptureBallTuning();
            var differences = XslValues.Keys.Where(k => current.Values[k] != XslValues[k]).ToArray();
            command.ReplyToCommand($"[SM] XSL B1 v1 matches={differences.Length == 0} blocked={blocked} backup={File.Exists(ConfigPath(XslBackup))} handling={_handling.Profile} walls={_wallAssistEnabled} impact={_ballImpactEnabled} roll={_rollingAssistEnabled}");
            command.ReplyToCommand($"[SM] Arena fix 1.1 map={_currentMapName} arena={OnArena} halfWidth={GoalHalfWidthNow:F1} postY={GoalPostY:F1} lineY={GoalLineNow:F1} plane={GoalPlaneNow:F1}");
            if (differences.Length > 0) command.ReplyToCommand("[SM] Diff: " + string.Join(", ", differences));
            return;
        }
        if (blocked)
        {
            command.ReplyToCommand("[SM] Use CS2 (tuned) with Football Mode off before changing the trial.");
            return;
        }
        command.ReplyToCommand(ChangeXslTrial(action == "restore"));
    }

    private string ChangeXslTrial(bool restore)
    {
        var next = CaptureBallTuning();
        if (!ValidateBallTuning(next)) return "[SM] Current tuning is invalid. No change.";
        var path = ConfigPath(XslBackup);
        var before = XslValues.Keys.ToDictionary(k => k, k => next.Values[k]);
        if (!restore && before.All(p => p.Value == XslValues[p.Key]))
            return "[SM] XSL B1 v1 already matches.";

        // Keep the first snapshot across restarts, repeat applies and manual edits.
        var exists = File.Exists(path);
        if (restore && !exists) return "[SM] No XSL backup. No change.";
        var backup = exists ? LoadJsonOrNull<Dictionary<string, float>>(XslBackup) : before;
        if (backup is null || backup.Count != before.Count || !before.Keys.All(backup.ContainsKey))
            return "[SM] Invalid XSL backup. No change.";
        foreach (var (key, value) in backup) next.Values[key] = value;
        if (!ValidateBallTuning(next)) return "[SM] Invalid XSL backup values. No change.";
        if (!restore)
        {
            foreach (var (key, value) in XslValues) next.Values[key] = value;
            if (!exists && !SaveJsonAtomic(XslBackup, before))
                return "[SM] Cannot save XSL backup. No change.";
        }
        if (!ApplyBallTuning(next)) return "[SM] Tuning was not saved. Backup retained.";
        _pawnApproachSamples.Clear();
        if (!restore) return "[SM] XSL B1 v1 applied. Return with css_sm2ball_xsl restore.";
        try { File.Delete(path); }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException)
        {
            return "[SM] Restored, but the XSL backup remains. Check directory permissions before reuse.";
        }
        return "[SM] Pre-XSL values restored.";
    }
}
