// SoccerMod CS:S: announcements and crowd reactions like the CS2 stadium announcer, with sounds the client already has.
#include <sourcemod>
#include <sdktools>
#include <clientprefs>
#include <somoe19_bridge>
#pragma semicolon 1
#pragma newdecls required

// goal frame, same brushes in both maps: posts x 124..132, bar z 97..105, y 1384..1392
#define POST_X 128.0
#define BAR_Z 101.0
#define FRAME_Y 1384.0

public Plugin myinfo = { name = "SoccerMod CS:S stadium", author = "Natsu", description = "Announcements and crowd", version = "1.0" };

static const char gCheer[] = "ka_soccer_2006/crowd_1.wav", gHorn[] = "ka_soccer_2006/crowdairhorn_.wav", gBoo[] = "ka_soccer_2006/crowdboo.wav";
ConVar gOn; Cookie gCookie; Handle gSync;
bool gText[MAXPLAYERS + 1], gCrowd[MAXPLAYERS + 1], gSounds;
bool gKickoff, gSecond, gMinute, gHave; float gLast, gChance, gHitAt, gPrev[3], gVel[3];
int gBall = INVALID_ENT_REFERENCE, gGoals[MAXPLAYERS + 1];

public void OnPluginStart()
{
	gOn = CreateConVar("soccer_stadium", "1", "Announcements and crowd reactions.");
	gCookie = new Cookie("soccer_stadium", "Announcements, crowd", CookieAccess_Private);
	gSync = CreateHudSynchronizer();
	RegConsoleCmd("sm_stadium", Cmd_Menu, "Announcements and crowd sounds on/off.");
	RegAdminCmd("sm2atmo", Cmd_Say, ADMFLAG_CONFIG, "Test: say <text> | crowd <cheer|horn|boo>");
	for (int i = 1; i <= MaxClients; i++) { gText[i] = gCrowd[i] = true; if (IsClientInGame(i) && AreClientCookiesCached(i)) OnClientCookiesCached(i); }
}

public void OnMapStart()
{
	gSounds = FileExists("sound/ka_soccer_2006/crowd_1.wav", true);
	if (gSounds) { PrecacheSound(gCheer); PrecacheSound(gHorn); PrecacheSound(gBoo); }
	gLast = gChance = gHitAt = -100.0; gKickoff = gSecond = gHave = false; gMinute = true; gBall = INVALID_ENT_REFERENCE;
}
public void OnClientPutInServer(int client) { gText[client] = gCrowd[client] = true; gGoals[client] = 0; }
public void OnClientCookiesCached(int client)
{
	char v[4]; gCookie.Get(client, v, sizeof(v));
	if (strlen(v) == 2) { gText[client] = v[0] == '1'; gCrowd[client] = v[1] == '1'; }
}

// ---------------------------------------------------------------- output
void Say(const char[] text, bool force = true)
{
	float now = GetGameTime();
	if (!gOn.BoolValue || (!force && now - gLast < 2.5)) return;
	gLast = now;
	SetHudTextParams(-1.0, 0.22, 2.6, 255, 215, 90, 255, 0, 0.0, 0.1, 0.4);
	for (int i = 1; i <= MaxClients; i++) if (IsClientInGame(i) && !IsFakeClient(i) && gText[i]) ShowSyncHudText(i, gSync, "%s", text);
	LogMessage("announce: %s", text);
}
void Crowd(const char[] sound, float volume)
{
	if (!gOn.BoolValue || !gSounds) return;
	int who[MAXPLAYERS], n;
	for (int i = 1; i <= MaxClients; i++) if (IsClientInGame(i) && !IsFakeClient(i) && gCrowd[i]) who[n++] = i;
	if (n) EmitSound(who, n, sound, SOUND_FROM_PLAYER, SNDCHAN_AUTO, SNDLEVEL_NORMAL, SND_NOFLAGS, volume);
	LogMessage("crowd: %s", sound);
}
void Later(float delay, const char[] text, int sound = 0) // sound 1 cheer, 2 horn
{
	DataPack p; CreateDataTimer(delay, T_Later, p, TIMER_FLAG_NO_MAPCHANGE); p.WriteString(text); p.WriteCell(sound);
}
public Action T_Later(Handle t, DataPack p)
{
	char s[96]; p.Reset(); p.ReadString(s, sizeof(s)); int sound = p.ReadCell();
	Say(s); if (sound) Crowd(sound == 2 ? gHorn : gCheer, 0.7);
	return Plugin_Stop;
}

// ---------------------------------------------------------------- match
public void SM19_OnMatchStart()
{
	gKickoff = true; gSecond = gMinute = false;
	for (int i = 1; i <= MaxClients; i++) gGoals[i] = 0;
	Say("Welcome to the match!"); Crowd(gCheer, 0.7);
}
public void SM19_OnKickoff()
{
	if (!gKickoff && !gSecond) return;
	Later(0.8, gSecond ? "The second half is under way!" : "Kick-off!"); gKickoff = gSecond = false;
}
public void SM19_OnHalftime(float seconds, int ct, int t) { gSecond = true; gMinute = false; Later(1.0, "Half time!", 1); }
public void SM19_OnMatchEnd(int reason, int ct, int t)
{
	gKickoff = gSecond = false; gMinute = true;
	if (reason != 2) Later(1.5, "Full time!", 2);
}
public void SM19_OnGoal(int winner, int scorer, bool own, int ct, int t)
{
	if (SM19_Phase() > 1) return;
	gHitAt = -100.0; gChance = GetGameTime(); // the crowd already reacts to the goal
	if (own) { Later(1.0, "Own goal!"); return; }
	char s[96], who[MAX_NAME_LENGTH];
	if (scorer) { GetClientName(scorer, who, sizeof(who)); Format(s, sizeof(s), "GOAL for the %s!\n%s", winner == 2 ? "Reds" : "Blues", who); }
	else Format(s, sizeof(s), "GOAL for the %s!", winner == 2 ? "Reds" : "Blues");
	Later(1.0, s);
	if (SM19_Phase() != 1) return;
	int mine = winner == 3 ? ct : t, other = winner == 3 ? t : ct, left = SM19_SecondsLeft(), goals = scorer ? ++gGoals[scorer] : 0;
	if (goals == 3) Later(3.6, "Hat-trick!", 2);
	else if (left >= 0 && left < 60) Later(3.6, "What a time to score!", 2);
	else if (mine == other) Later(3.6, "The equaliser!");
	else if (mine == other + 1) Later(3.6, "They take the lead!");
	else if (GetVectorLength(gVel) >= 2200.0) Later(3.6, "What a strike!");
}
void Chance(const char[] text, const char[] sound, float volume)
{
	float now = GetGameTime();
	if (now - gChance < 10.0) return;
	gChance = now; Say(text, false); if (sound[0]) Crowd(sound, volume);
}
public void SM19_OnSave(int client) { if (SM19_Phase() == 1) Chance("What a save!", gCheer, 0.5); }

// ---------------------------------------------------------------- ball, only watched
public void OnGameFrame()
{
	if (!gOn.BoolValue || SM19_Phase() != 1) { gHave = false; return; }
	int left = SM19_SecondsLeft();
	if (!gMinute && left >= 55 && left <= 60) { gMinute = true; Say("One minute to go!"); }
	int b = Ball(); if (b == -1) { gHave = false; return; }
	float p[3], v[3], c[3]; GetEntPropVector(b, Prop_Data, "m_vecAbsOrigin", p);
	for (int k = 0; k < 3; k++) v[k] = (p[k] - gPrev[k]) / GetTickInterval();
	if (!gHave || GetVectorDistance(p, gPrev) > 100.0) { gHave = true; gPrev = p; gVel[0] = gVel[1] = gVel[2] = 0.0; return; }
	float x = FloatAbs(p[0]), y = FloatAbs(p[1]), before = FloatAbs(gPrev[1]), now = GetGameTime();
	MakeVectorFromPoints(gVel, v, c);
	if (now - gHitAt > 1.0 && y > FRAME_Y - 40.0 && y < FRAME_Y + 40.0 && GetVectorLength(gVel) > 150.0 && GetVectorLength(c) > 120.0 && !PlayerNear(p))
	{
		bool post = FloatAbs(x - POST_X) < 28.0 && p[2] < BAR_Z + 26.0, bar = x < POST_X + 24.0 && FloatAbs(p[2] - BAR_Z) < 28.0;
		if (post || bar) { gHitAt = now; LogMessage("frame hit %.0f %.0f %.0f", p[0], p[1], p[2]); Chance(bar && !post ? "Off the crossbar!" : "Off the post!", gBoo, 0.7); }
	}
	if (before < FRAME_Y && y >= FRAME_Y && GetVectorLength(v) >= 100.0 && x <= POST_X + 44.0 && p[2] <= BAR_Z + 44.0 && (x > POST_X - 4.0 || p[2] > BAR_Z - 4.0))
		Chance("Just wide!", "", 0.0); // the map itself plays the boo here
	gPrev = p; gVel = v;
}
bool PlayerNear(const float p[3])
{
	float q[3];
	for (int i = 1; i <= MaxClients; i++) if (IsClientInGame(i) && IsPlayerAlive(i)) { GetClientAbsOrigin(i, q); q[2] = p[2]; if (GetVectorDistance(p, q) < 64.0) return true; }
	return false;
}
int Ball()
{
	int b = EntRefToEntIndex(gBall); if (b > 0) return b;
	if (GetGameTickCount() % 16) return -1;
	char n[16];
	for (b = -1; (b = FindEntityByClassname(b, "func_physbox")) != -1;)
	{
		GetEntPropString(b, Prop_Data, "m_iName", n, sizeof(n));
		if (StrEqual(n, "ballon") || StrEqual(n, "ball")) { gBall = EntIndexToEntRef(b); gHave = false; return b; }
	}
	return -1;
}

// ---------------------------------------------------------------- settings
public Action Cmd_Menu(int client, int args) { if (client) StadiumMenu(client); return Plugin_Handled; }
void StadiumMenu(int client)
{
	Menu m = new Menu(MenuH); char l[48]; m.SetTitle("Soccer Mod - Stadium");
	Format(l, sizeof(l), "Announcements: %s", gText[client] ? "ON" : "OFF"); m.AddItem("t", l);
	Format(l, sizeof(l), "Crowd reactions: %s", gCrowd[client] ? "ON" : "OFF"); m.AddItem("c", l);
	m.Display(client, MENU_TIME_FOREVER);
}
public int MenuH(Menu m, MenuAction a, int client, int choice)
{
	if (a == MenuAction_End) delete m;
	else if (a == MenuAction_Select)
	{
		if (choice == 0) gText[client] = !gText[client]; else gCrowd[client] = !gCrowd[client];
		char v[4]; Format(v, sizeof(v), "%d%d", gText[client], gCrowd[client]); if (AreClientCookiesCached(client)) gCookie.Set(client, v);
		StadiumMenu(client);
	}
	return 0;
}
public Action Cmd_Say(int client, int args)
{
	char a[16], s[96]; GetCmdArg(1, a, sizeof(a)); GetCmdArg(2, s, sizeof(s));
	if (args < 2) ReplyToCommand(client, "Usage: sm2atmo say \"<text>\" | crowd <cheer|horn|boo>");
	else if (StrEqual(a, "say")) Say(s); else Crowd(StrEqual(s, "horn") ? gHorn : StrEqual(s, "boo") ? gBoo : gCheer, 0.7);
	return Plugin_Handled;
}
