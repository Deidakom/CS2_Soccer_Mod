using System.Reflection;
using System.Runtime.CompilerServices;
using CounterStrikeSharp.API.Modules.Utils;
using Microsoft.Extensions.Logging.Abstractions;
using SoccerModMvp;

internal static class KitPrecacheChecks
{
    internal static void Run()
    {
        const BindingFlags instance = BindingFlags.Instance | BindingFlags.NonPublic;
        var type = typeof(SoccerModMvpPlugin);
        var plugin = RuntimeHelpers.GetUninitializedObject(type);
        void Set(string name, object value) => type.GetField(name, instance)!.SetValue(plugin, value);
        object Call(string name, params object[] args) => type.GetMethod(name, instance)!.Invoke(plugin, args)!;
        (string? Path, bool Kit) Resolve(CsTeam team, bool gk = false)
        {
            var args = new object[] { team, gk, false };
            var path = (string?)Call("ResolveTeamModel", args);
            return (path, (bool)args[2]);
        }
        var names = new[] { "Home", "Away", "GkHome", "GkAway" };
        foreach (var name in names) Set("_kitModel" + name, $"models/kits/{name}.vmdl");
        type.GetProperty("Logger")!.SetValue(plugin, NullLogger.Instance);
        // The jersey addon MultiAddonManager mounts, as compiled resources.
        var mounted = new HashSet<string>(names.Select(name => $"models/kits/{name}.vmdl_c").Append("models/kits/replacement.vmdl_c"),
            StringComparer.OrdinalIgnoreCase);
        Set("_mountedAddonFiles", (Func<HashSet<string>>)(() => mounted));
        Set("_teamModelMode", TeamModelMode.Kits);
        if (Resolve(CsTeam.Terrorist) != ("agents/models/tm_phoenix/tm_phoenix.vmdl", false))
            throw new Exception("Hot reload must use the stock model and tint until kit precache runs.");

        var resources = new List<string>();
        Call("CaptureKitResources", (Action<string>)resources.Add);
        if (!resources.SequenceEqual(names.Select(name => $"models/kits/{name}.vmdl")))
            throw new Exception("All four configured kit resources must be registered.");
        Set("_kitModelHome", "models/kits/replacement.vmdl");
        if (Resolve(CsTeam.Terrorist) != ("models/kits/Home.vmdl", true))
            throw new Exception("A mid-map kit edit must not assign an unregistered replacement.");
        if (Resolve(CsTeam.CounterTerrorist, true) != ("models/kits/GkAway.vmdl", true))
            throw new Exception("The away goalkeeper must keep its registered model.");
        Set("_teamsSwapped", true);
        // The scoreboard and kit colours stay on their T/CT side. Only numbers follow squads.
        if (Resolve(CsTeam.CounterTerrorist) != ("models/kits/Away.vmdl", true)
            || Resolve(CsTeam.Terrorist) != ("models/kits/Home.vmdl", true)
            || Resolve(CsTeam.Terrorist, true) != ("models/kits/GkHome.vmdl", true)
            || Resolve(CsTeam.CounterTerrorist, true) != ("models/kits/GkAway.vmdl", true)
            || !(bool)Call("IsHomeSquad", CsTeam.CounterTerrorist))
            throw new Exception("Kit colours must match the scoreboard while squad identity swaps.");
        Call("CaptureKitResources", (Action<string>)resources.Add);
        if (Resolve(CsTeam.Terrorist) != ("models/kits/replacement.vmdl", true))
            throw new Exception("The next precache pass must activate pending kit changes.");
        Set("_teamModelMode", TeamModelMode.Off);
        if (Resolve(CsTeam.CounterTerrorist) != (null, false))
            throw new Exception("Off must preserve the player's model without the kit tint.");
        Set("_teamModelMode", TeamModelMode.Kits);
        try { Call("CaptureKitResources", (Action<string>)(_ => throw new InvalidOperationException("precache failed"))); }
        catch (TargetInvocationException ex) when (ex.InnerException is InvalidOperationException) { }
        if (Resolve(CsTeam.CounterTerrorist) != ("agents/models/ctm_sas/ctm_sas.vmdl", false))
            throw new Exception("A failed precache pass cannot leave a stale kit snapshot active.");

        // Jersey addon not mounted (MultiAddonManager off, addon missing or
        // incomplete): nothing custom is registered or assigned, stock stays.
        mounted.Remove("models/kits/GkAway.vmdl_c");
        resources.Clear();
        Call("CaptureKitResources", (Action<string>)resources.Add);
        if (resources.Count != 0 || Resolve(CsTeam.Terrorist) != ("agents/models/tm_phoenix/tm_phoenix.vmdl", false))
            throw new Exception("Kit models the server does not have must never be assigned: that player would get a black screen.");
        if (type.GetField("_kitModelsMissing", instance)!.GetValue(plugin) is not string missing || missing != "models/kits/GkAway.vmdl")
            throw new Exception("The missing kit model must be reported by path.");

        // Stock kit defaults ship with the game and need no addon lookup at all.
        foreach (var (name, path) in names.Zip(new[] { "a", "b", "c", "d" }, (name, v) => (name, $"agents/models/tm_leet/tm_leet_variant{v}.vmdl")))
            Set("_kitModel" + name, path);
        Set("_mountedAddonFiles", (Func<HashSet<string>>)(() => throw new InvalidOperationException("no addon lookup for stock models")));
        Set("_teamsSwapped", false);
        resources.Clear();
        Call("CaptureKitResources", (Action<string>)resources.Add);
        if (resources.Count != 4 || Resolve(CsTeam.Terrorist) != ("agents/models/tm_leet/tm_leet_varianta.vmdl", true))
            throw new Exception("Stock kit models must stay usable without any mounted addon.");

        var normalize = type.GetMethod("TryNormalizeKitPath", BindingFlags.Static | BindingFlags.NonPublic)!;
        foreach (var value in new[] { "../kit.vmdl", "/models/kit.vmdl", "models/../kit.vmdl", "models//kit.vmdl",
                     "C:\\models\\kit.vmdl", "https://example/kit.vmdl", "models/kit.vmdl_c", "models/kit x.vmdl", "models/.vmdl", "models/kit\n.vmdl" })
        {
            var args = new object[] { value, "" };
            if ((bool)normalize.Invoke(null, args)!) throw new Exception($"Invalid kit path accepted: {value}");
        }
        var valid = new object[] { " models\\soccermod\\kits\\kit_home.vmdl ", "" };
        if (!(bool)normalize.Invoke(null, valid)! || (string)valid[1] != "models/soccermod/kits/kit_home.vmdl")
            throw new Exception("Windows separators must normalize to a relative resource path.");
        Console.WriteLine("Kit precache checks passed: hot reload, mid-map edits, map activation, missing addon models, squad/GK mapping and invalid paths.");
    }
}
