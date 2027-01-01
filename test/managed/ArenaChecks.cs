using SoccerModMvp;
using System.Reflection;
using System.Runtime.CompilerServices;

internal static class ArenaChecks
{
    internal static void Run()
    {
        const BindingFlags flags = BindingFlags.Instance | BindingFlags.NonPublic;
        var type = typeof(SoccerModMvpPlugin);
        var plugin = RuntimeHelpers.GetUninitializedObject(type);
        void Set(string key, object value) => type.GetField(key, flags)!.SetValue(plugin, value);
        void Expect(string key, float expected)
        {
            var value = (float)type.GetProperty(key, flags)!.GetValue(plugin)!;
            if (!(Math.Abs(value - expected) < .001f)) throw new Exception($"{key} expected {expected}, got {value}.");
        }
        Set("_goalLineY", 1400f);
        Set("_goalHalfWidthX", 200f);
        Set("_goalDepthRequired", 18.805f);
        Set("_ballSize", 15f / 18.805f);
        foreach (var name in new[] { "soccer_soccermod_arena", "KA_SOCCERMOD_STADIUM" })
        {
            Set("_currentMapName", name);
            var id = type.GetMethod("MapWorkshopId", BindingFlags.Static | BindingFlags.NonPublic)!.Invoke(null, new object[] { name });
            if ((string)id! != "3811382872") throw new Exception("Arena reload must stay on the correct workshop item.");
            Expect("GoalHalfWidthNow", 127);
            Expect("GoalPostY", 1388);
            Expect("GoalLineNow", 1391);
            Expect("GoalPlaneNow", 1406);
        }
        Set("_currentMapName", "soccer_cssl_stadium_v8");
        Expect("GoalHalfWidthNow", 200);
        Expect("GoalPlaneNow", 1415);
        Set("_currentMapName", "soccer_soccermod_arena");
        Set("_goalHalfWidthX", 124f);
        Set("_goalLineY", 1380f);
        Expect("GoalHalfWidthNow", 124);
        Expect("GoalLineNow", 1387);
        Expect("GoalPlaneNow", 1402);
        Set("_currentMapName", "soccer_indoor_hall");
        Expect("GoalPlaneNow", 1165);
        foreach (var sign in new[] { -1, 1 })
            if (BallContactMath.SeparatingSpeed(sign * 100, sign * 2) != sign * 100
                || BallContactMath.SeparatingSpeed(sign * 100, 0) != sign * 100
                || BallContactMath.SeparatingSpeed(sign * 100, -sign * 2) != 0)
                throw new Exception("Net correction must only stop motion into the net.");
        bool Overlap(float z, float height) => BallContactMath.PushHeightOverlaps(z, 15, 0, height, 2, 80);
        if (!Overlap(15, 54) || !Overlap(72, 72) || Overlap(72, 54) || Overlap(-14, 72)
            || Overlap(20, 0) || Overlap(float.NaN, 54) || !Overlap(69, 54) || Overlap(69.1f, 54))
            throw new Exception("Player height, overhead clearance or jumping contact incorrect.");
        Console.WriteLine("Arena checks passed for workshop ID, goal dimensions, calibration and player contact height.");
    }
}
