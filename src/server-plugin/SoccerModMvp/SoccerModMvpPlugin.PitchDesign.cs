using CounterStrikeSharp.API;
using CounterStrikeSharp.API.Core;
using CounterStrikeSharp.API.Modules.Commands;
using CounterStrikeSharp.API.Modules.Timers;
using CounterStrikeSharp.API.Modules.Utils;
using Microsoft.Extensions.Logging;

namespace SoccerModMvp;

// 2026-09-28 owner: other mowing patterns for the pitch, chosen per player in
// !menu - Settings - Visuals ("Pitch design"): Classic (the map's own floor)
// or one of four Feature Package designs (tools/pitch/generate-pitch-designs.mjs:
// one flat model over the grass area, skin 0..3, unlit with the roof shadow
// baked into the vertex colours). All four props exist for everyone; each
// player is sent only the one they chose (CheckTransmit Remove only). The
// 3D grass on top carries the chosen design too (PitchGrass.cs). Server flag file; the
// round restart deletes our props, so they are re-applied on round start and
// every 2 s.
public sealed partial class SoccerModMvpPlugin
{
    private const string PitchDesignFlagFile = "soccermod_pitch_designs.enabled";
    private const string PitchDesignPrefsFile = "soccermod_pitch_design_prefs.json";
    private const string DarkerGreenPrefsFile = "soccermod_darker_green_prefs.json";
    private const string PitchDesignModel = "models/soccermod/pitch/pitch_designs.vmdl";
    private const string PitchDesignTargetName = "sm2_pitch_design";
    private const float PitchDesignLift = 0.4f; // above the floor, below the 2nd grass shell
    private const int PitchDesignDefault = 3; // 2027-01-01 owner: Diamond is the default pitch design
    private const bool DarkerGreenDefault = true; // 2027-01-01 owner: Darker green (~50% darker) is default ON
    private static readonly string[] PitchDesignNames = { "Classic", "Stripes", "Lengthwise", "Diamond", "Circles" };

    private bool _pitchDesignPrecached;
    private bool _pitchDesignClassicPrecached;
    private readonly CDynamicProp?[] _pitchDesignProps = new CDynamicProp?[4];
    private readonly CDynamicProp?[] _pitchDesignDarkProps = new CDynamicProp?[4];
    private CDynamicProp? _pitchDesignClassicProp;
    private CDynamicProp? _pitchDesignClassicDarkProp;
    private Dictionary<ulong, int> _pitchDesignPrefs = new();
    private Dictionary<ulong, bool> _darkerGreenPrefs = new();

    private bool PitchDesignAvailable => _pitchDesignPrecached && FlagFileOn(PitchDesignFlagFile) && (IsFoundationMap(_currentMapName) || OnHall && !OnGym && !OnStreet && !OnPool);   // the gym has a parquet floor

    private int PitchDesignOf(CCSPlayerController player) =>
        _pitchDesignPrefs.TryGetValue(SteamIdOf(player), out var d) && d >= 0 && d < PitchDesignNames.Length ? d : PitchDesignDefault;

    private bool DarkerGreenOf(CCSPlayerController player) =>
        _darkerGreenPrefs.TryGetValue(SteamIdOf(player), out var on) ? on : DarkerGreenDefault;

    private void ToggleDarkerGreen(CCSPlayerController player)
    {
        var id = SteamIdOf(player);
        if (id == 0) return;
        var next = !DarkerGreenOf(player);
        if (next == DarkerGreenDefault) _darkerGreenPrefs.Remove(id); else _darkerGreenPrefs[id] = next;
        SaveJsonAtomic(DarkerGreenPrefsFile, _darkerGreenPrefs);
        player.PrintToChat($" \x04[SM]\x01 Darker green: \x04{(next ? "On" : "Off")}\x01 (!menu - Settings - Stadium).");
    }

    private void CyclePitchDesign(CCSPlayerController player)
    {
        var id = SteamIdOf(player);
        if (id == 0) return;
        var next = (PitchDesignOf(player) + 1) % PitchDesignNames.Length;
        if (next == PitchDesignDefault) _pitchDesignPrefs.Remove(id); else _pitchDesignPrefs[id] = next;
        SaveJsonAtomic(PitchDesignPrefsFile, _pitchDesignPrefs);
        player.PrintToChat($" \x04[SM]\x01 Pitch design: \x04{PitchDesignNames[next]}\x01 (!menu - Settings - Stadium).");
    }

    private void PitchDesignOnLoad()
    {
        _pitchDesignPrefs = LoadJsonOrNull<Dictionary<ulong, int>>(PitchDesignPrefsFile) ?? new();
        _darkerGreenPrefs = LoadJsonOrNull<Dictionary<ulong, bool>>(DarkerGreenPrefsFile) ?? new();
        AddCommand("css_sm2pitch", "Admin: pitch design status.", (player, command) =>
        {
            if (!RequirePermission(player, command, "admin")) return;
            if (command.ArgCount >= 3 && command.GetArg(1) == "glow")
            {
                var which = command.GetArg(2).ToLowerInvariant();
                foreach (var (flag, on) in new[] { (GrassGlowAFlag, which == "a"), (GrassGlowBFlag, which == "b") })
                {
                    if (on) File.WriteAllText(ConfigPath(flag), "");
                    else if (File.Exists(ConfigPath(flag))) File.Delete(ConfigPath(flag));
                }
                command.ReplyToCommand($"[SM] Design grass: {(which is "a" or "b" ? "glow " + which : "fine cutout")} (applies within 2 s; glow needs the glow tiles mounted: {_grassGlowPrecached}).");
                return;
            }
            command.ReplyToCommand($"[SM] Pitch designs: flag={File.Exists(ConfigPath(PitchDesignFlagFile))} precached={_pitchDesignPrecached} props={_pitchDesignProps.Count(p => p is { IsValid: true })} prefs={_pitchDesignPrefs.Count} grass_cutout={_grassDesignPrecached}/{_grassCutTiles.Count(c => c.IsValid)}");
            foreach (var line in PitchGrassDiag()) command.ReplyToCommand(line);
            if (command.ArgCount >= 2 && command.GetArg(1) == "transmit") { _grassTransmitDiag = true; command.ReplyToCommand("[SM] transmit snapshot on the next tick -> server log grass_transmit_diag"); }
        });
        RegisterListener<Listeners.OnServerPrecacheResources>(manifest =>
        {
            _pitchDesignPrecached = false;
            _pitchDesignClassicPrecached = false;
            if (!File.Exists(ConfigPath(PitchDesignFlagFile))) return;
            if (HallLoading)
            {
                // the indoor hall: its own design floors in the map's Workshop item (HallLayout.cs)
                if (!MountedAddonFiles().Contains(HallPitchDesignModels[0] + "_c"))
                {
                    Logger.LogInformation("[SM2DIAG] pitch_design_unavailable reason=model_not_in_mounted_workshop_items model={Model}", HallPitchDesignModels[0]);
                    return;
                }
                foreach (var model in HallPitchDesignModels) manifest.AddResource(model);
                _pitchDesignPrecached = true;
                return;
            }
            if (ArenaLoading)
            {
                // the arena has its own high-resolution design floors in the map's Workshop item (ArenaLayout.cs)
                var mounted = MountedAddonFiles();
                if (!mounted.Contains(ArenaPitchDesignModels[0] + "_c"))
                {
                    Logger.LogInformation("[SM2DIAG] pitch_design_unavailable reason=model_not_in_mounted_workshop_items model={Model}", ArenaPitchDesignModels[0]);
                    return;
                }
                foreach (var model in ArenaPitchDesignModels) manifest.AddResource(model);
                if (mounted.Contains(ArenaPitchDesignClassicModel + "_c"))
                {
                    manifest.AddResource(ArenaPitchDesignClassicModel);
                    _pitchDesignClassicPrecached = true;
                }
                _pitchDesignPrecached = true;
                return;
            }
            if (!MountedAddonFiles().Contains(PitchDesignModel + "_c"))
            {
                Logger.LogInformation("[SM2DIAG] pitch_design_unavailable reason=model_not_in_mounted_workshop_items model={Model}", PitchDesignModel);
                return;
            }
            manifest.AddResource(PitchDesignModel);
            _pitchDesignPrecached = true;
        });
        RegisterListener<Listeners.OnMapStart>(_ =>
        {
            Array.Clear(_pitchDesignProps);
            Array.Clear(_pitchDesignDarkProps);
            _pitchDesignClassicProp = null;
            _pitchDesignClassicDarkProp = null;
            AddTimer(1.0f, () => PitchDesignEnsure("map_start"), TimerFlags.STOP_ON_MAPCHANGE);
            AddTimer(2.0f, () => PitchDesignEnsure("maintenance"), TimerFlags.REPEAT | TimerFlags.STOP_ON_MAPCHANGE);
        });
        RegisterEventHandler<EventRoundStart>((_, _) =>
        {
            Server.NextFrame(() => PitchDesignEnsure("round_start"));
            return HookResult.Continue;
        });
        RegisterListener<Listeners.CheckTransmit>(PitchDesignCheckTransmit);
    }

    // Floor skin of design prop i (0-3): + 4 / + 8 for the glow test (PitchGrass.cs).
    private int _pitchDesignSkinMode;
    private int PitchDesignSkin(int i) => OnArena || OnHall ? 0 : i + 4 * GrassDesignMode;   // arena: one model per design

    private CDynamicProp? SpawnPitchDesignProp(string model, int skinIdx)
    {
        var prop = Utilities.CreateEntityByName<CDynamicProp>("prop_dynamic");
        if (prop is null || !prop.IsValid) return null;
        using var keyValues = new CEntityKeyValues();
        keyValues.SetString("targetname", PitchDesignTargetName);
        keyValues.SetString("model", model);
        keyValues.SetInt("solid", 0);
        keyValues.SetInt("disableshadows", 1);
        keyValues.SetVector("origin", new Vector(0.0f, 0.0f, StadiumPitchPlaneZ + PitchDesignLift));
        keyValues.SetAngle("angles", new QAngle(0.0f, 0.0f, 0.0f));
        prop.DispatchSpawn(keyValues);
        if (!prop.IsValid) return null;
        prop.Entity!.Name = PitchDesignTargetName;
        prop.AcceptInput("DisableCollision");
        if (skinIdx > 0) prop.AcceptInput("Skin", value: skinIdx.ToString(System.Globalization.CultureInfo.InvariantCulture));
        return prop;
    }

    private void PitchDesignEnsure(string reason)
    {
        GrassDesignEnsure(reason);
        if (_pitchDesignSkinMode != GrassDesignMode)
        {
            _pitchDesignSkinMode = GrassDesignMode;
            for (var i = 0; i < _pitchDesignProps.Length; i++)
                if (_pitchDesignProps[i] is { IsValid: true } prop)
                    prop.AcceptInput("Skin", value: PitchDesignSkin(i).ToString(System.Globalization.CultureInfo.InvariantCulture));
        }
        if (!PitchDesignAvailable) return;
        var spawned = 0;
        for (var skin = 0; skin < _pitchDesignProps.Length; skin++)
        {
            if (_pitchDesignProps[skin] is not { IsValid: true })
            {
                var p = SpawnPitchDesignProp(OnHall ? HallPitchDesignModels[skin] : OnArena ? ArenaPitchDesignModels[skin] : PitchDesignModel, PitchDesignSkin(skin));
                if (p is null) return;
                _pitchDesignProps[skin] = p;
                spawned++;
            }
            if (OnArena && _pitchDesignDarkProps[skin] is not { IsValid: true })
            {
                var dp = SpawnPitchDesignProp(ArenaPitchDesignModels[skin], 1);
                if (dp is not null) { _pitchDesignDarkProps[skin] = dp; spawned++; }
            }
        }
        if (OnArena && _pitchDesignClassicPrecached)
        {
            if (_pitchDesignClassicProp is not { IsValid: true })
            {
                var cp = SpawnPitchDesignProp(ArenaPitchDesignClassicModel, 0);
                if (cp is not null) { _pitchDesignClassicProp = cp; spawned++; }
            }
            if (_pitchDesignClassicDarkProp is not { IsValid: true })
            {
                var cdp = SpawnPitchDesignProp(ArenaPitchDesignClassicModel, 1);
                if (cdp is not null) { _pitchDesignClassicDarkProp = cdp; spawned++; }
            }
        }
        if (spawned > 0) Logger.LogInformation("[SM2DIAG] pitch_design_spawned reason={Reason} count={Count}", reason, spawned);
    }

    private void PitchDesignCheckTransmit(CCheckTransmitInfoList infoList)
    {
        if (_pitchDesignProps.All(p => p is null) && _pitchDesignClassicProp is null) return;
        foreach ((CCheckTransmitInfo info, CCSPlayerController? receiver) in infoList)
        {
            if (receiver is not { IsValid: true }) continue;
            var design = PitchDesignOf(receiver); // 0 = Classic, 1..4 = Stripes..Circles
            var dark = OnArena && DarkerGreenOf(receiver);
            var chosen = design - 1;
            for (var skin = 0; skin < _pitchDesignProps.Length; skin++)
            {
                if (_pitchDesignProps[skin] is { IsValid: true } prop && !(skin == chosen && !dark))
                    info.TransmitEntities.Remove(prop);
                if (_pitchDesignDarkProps[skin] is { IsValid: true } dprop && !(skin == chosen && dark))
                    info.TransmitEntities.Remove(dprop);
            }
            if (_pitchDesignClassicProp is { IsValid: true } cprop && !(design == 0 && !dark))
                info.TransmitEntities.Remove(cprop);
            if (_pitchDesignClassicDarkProp is { IsValid: true } cdprop && !(design == 0 && dark))
                info.TransmitEntities.Remove(cdprop);
        }
    }

    // 2026-09-28: design grass chunks were not drawn for the owner; what the
    // entities really carry, next to a classic grass tile.
    private IEnumerable<string> PitchGrassDiag()
    {
        string Describe(string label, CDynamicProp? e)
        {
            if (e is not { IsValid: true }) return $"[SM] {label}: none";
            var model = e.CBodyComponent?.SceneNode?.GetSkeletonInstance()?.ModelState.ModelName ?? "?";
            return $"[SM] {label}: index={e.Index} model={model} origin={e.AbsOrigin} mins={e.Collision.Mins} maxs={e.Collision.Maxs} effects={e.Effects} solid={e.Collision.SolidType}";
        }
        yield return Describe("classic_tile", _grassTiles.FirstOrDefault());
        yield return Describe("cutout_tile", _grassCutTiles.FirstOrDefault());
    }
}
