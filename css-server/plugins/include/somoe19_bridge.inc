#if defined _somoe19_bridge_included
 #endinput
#endif
#define _somoe19_bridge_included
native bool SM19_IsKeeper(int client);
native int SM19_Phase();
native bool SM19_GKBox(int team, float lo[3], float hi[3]);
native bool SM19_Score(int team, int delta);
native int SM19_Card(int target, int kind);
native void SM19_TeamName(int team, const char[] name);
native bool SM19_IsAdmin(int client, const char[] module);
native void SM19_OpenMenu(int client, int which);
// match statistics by STEAM_ id, e.g. "points", "goals", "saves"
native int SM19_Stat(const char[] steam, const char[] key);
native int SM19_SecondsLeft();
native int SM19_Positions(const char[] steam);
native bool SM19_SprintHud(int client, float xy[2], int rgb[3]);
forward void SM19_OnMatchStart();
forward void SM19_OnKickoff();
forward void SM19_OnMatchEnd(int reason, int ct, int t);
forward void SM19_OnHalftime(float seconds, int ct, int t);
forward void SM19_OnGoal(int winner, int scorer, bool own, int ct, int t);
forward void SM19_OnSave(int client);
forward void SM19_OnHit(int client, int ball);
forward int SM19_OnFirstPick(int ct, int t);
forward void SM19_OnCapPick(int team, int target);
forward void SM19_OnPickLabel(int client, char[] name, int max);
public SharedPlugin __pl_somoe19_bridge = { name = "somoe19_bridge", file = "soccer_mod.smx", required = 1 };
