using SoccerModMvp;
using System.Collections;
using System.Reflection;
using System.Runtime.CompilerServices;

internal static class XslTrialChecks
{
    internal static void Run()
    {
        static void Check(bool ok, string why) { if (!ok) throw new Exception(why); }
        var dir = Directory.CreateTempSubdirectory("soccermod-xsl-").FullName;
        var backup = Path.Combine(dir, "soccermod_before_xsl_b1_v1.json");
        var type = typeof(SoccerModMvpPlugin);
        const BindingFlags flags = BindingFlags.Instance | BindingFlags.NonPublic;
        var plugin = RuntimeHelpers.GetUninitializedObject(type);
        object Call(string name, params object[] args) => type.GetMethod(name, flags)!.Invoke(plugin, args)!;
        string Trial(bool restore) => (string)Call("ChangeXslTrial", restore);
        Dictionary<string, float> Current()
        {
            var tuning = Call("CaptureBallTuning");
            return (Dictionary<string, float>)tuning.GetType().GetProperty("Values")!.GetValue(tuning)!;
        }
        void Start()
        {
            plugin = RuntimeHelpers.GetUninitializedObject(type);
            type.GetProperty("ModulePath")!.SetValue(plugin, Path.Combine(dir, "SoccerModNativeHull.dll"));
            type.GetProperty("Logger")!.SetValue(plugin, Microsoft.Extensions.Logging.Abstractions.NullLogger<SoccerModMvpPlugin>.Instance);
            foreach (var name in new[] { "_rollingSamples", "_knifeSwings", "_heldKnifeSwings", "_landingSamples",
                "_ballTrails", "_pawnImpacts", "_recentBallVelocities", "_trainingBalls", "_ballUndo", "_pawnApproachSamples" })
            {
                var field = type.GetField(name, flags)!;
                field.SetValue(plugin, Activator.CreateInstance(field.FieldType));
            }
            type.GetField("_kickSoundName", flags)!.SetValue(plugin, "");
            foreach (var dial in (IEnumerable)Call("BallDials"))
            {
                object Get(string name) => dial.GetType().GetProperty(name)!.GetValue(dial)!;
                ((Action<float>)Get("Write"))((float)Get("Min"));
            }
            Call("BallSettingsOnLoad");
        }
        try
        {
            Start();
            var original = Current();
            Check(Trial(true).Contains("No XSL backup"), "Restore must require a backup.");
            Check(Trial(false).Contains("applied"), "Trial did not apply.");
            var values = Current();
            var saved = File.ReadAllText(backup);
            Check(Trial(false).Contains("already") && File.ReadAllText(backup) == saved, "Double apply lost the backup.");
            Start();
            Check(values.All(p => Current()[p.Key] == p.Value), "Restart changed a dial.");
            float Target(float approach, float speed) => BallContactMath.PushTarget(approach, speed,
                values["ballPushTransferRatio"], values["ballPushMaxSpeed"], values["ballPushMinSpeed"],
                15, values["ballPushSmoothStart"] == 1);
            Check(Target(50, 0) == 40 && Math.Abs(Target(250, 0) - 180) < .001f, "Dribbling targets.");
            Check(Math.Abs(250 * (1 - values["ballPushPlayerSlowdown"]) - 50) < .001f, "Run-in.");
            Check(values["kickDuelWindowSeconds"] == .05f && values["kickCssLaunchAngles"] == 1, "Knife.");
            Check(Math.Abs(values["ballSize"] * 18.805f - 15) < .001f, "Ball radius.");
            Check(BallContactMath.GroundBounceVertical(-750, 0, values["groundBounceRestitution"], 80) is > 127 and < 128, "Bounce.");
            Check(BallContactMath.CssRollAllowance(186, 1, values["rollDecayPerSecond"], values["rollResistance"]) is > 106 and < 109, "Roll.");
            for (var i = 0; i < 1600; i++)
            {
                var speed = i / 100f;
                Check(Math.Abs(Target(5, speed) - Target(5, speed + .01f)) < .03f, "Start discontinuity.");
                Check(BallContactMath.PushTarget(5, speed, 1.26f, 396, 135, 15, false)
                    == (speed < 15 ? 135 : 5 * 1.26f), "Legacy changed.");
            }
            Check(BallDialLegacy.FillMissing(new())["ballPushSmoothStart"] == 0, "Old presets must opt out.");
            File.WriteAllText(backup, "{}");
            Check(Trial(true).Contains("Invalid") && Current()["ballPushMinSpeed"] == 40, "Corrupt backup applied.");
            File.WriteAllText(backup, saved);
            type.GetField("_ballResetX", flags)!.SetValue(plugin, 123f);
            Check(Trial(true).Contains("restored") && !File.Exists(backup), "Restore after restart failed.");
            Start();
            original["ballResetX"] = 123;
            var restored = Current();
            Check(original.All(p => restored[p.Key] == p.Value), "Rollback changed unrelated tuning.");
            Directory.CreateDirectory(backup);
            Check(Trial(false).Contains("Cannot save") && Current()["ballPushMinSpeed"] == original["ballPushMinSpeed"], "Failed backup changed live settings.");
            Console.WriteLine("XSL B1 trial checks passed including restart, rollback and 1600 transition samples.");
        }
        finally { Directory.Delete(dir, true); }
    }
}
