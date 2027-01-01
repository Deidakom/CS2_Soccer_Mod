// SoccerMod CS:S additions: features of the CS2 server that SoMoE-19 lacks.
// Uses the bridge natives of our SoMoE-19 build. Never touches the ball.
#include <sourcemod>
#include <sdktools>
#include <sdkhooks>
#include <cstrike>
#include <clientprefs>
#include <somoe19_bridge>
#pragma semicolon 1
#pragma newdecls required

#define TAG "\x04[Soccer Mod]\x01"
#define SPEED 1.25          // CS2: 3 s full drain, 1 s delay, 7.5 s full recharge
#define SPEED_KEEPER 1.175  // unlimited in the own keeper box
#define SPEED_LIBERO 1.15   // deepest player behind the keeper
#define PITCH_X 1024.0
#define PITCH_Y 1381.0

public Plugin myinfo = { name = "SoccerMod CS:S additions", author = "Natsu", description = "CS2 server features for CS:S", version = "1.0" };

float gStamina[MAXPLAYERS + 1], gRegenAt[MAXPLAYERS + 1], gLast[MAXPLAYERS + 1], gHudAt[MAXPLAYERS + 1];
bool gActive[MAXPLAYERS + 1], gExhausted[MAXPLAYERS + 1], gRelease[MAXPLAYERS + 1], gDown[MAXPLAYERS + 1], gFree[MAXPLAYERS + 1], gHudShown[MAXPLAYERS + 1];
bool gHold[MAXPLAYERS + 1], gChat[MAXPLAYERS + 1];
int gHud[MAXPLAYERS + 1]; // 0 always, 1 during activity, 2 off
int gLibero[4];
bool gBridge;
Cookie gCookie;
ConVar gSprintOn, gRadar;

public void OnPluginStart()
{
	gSprintOn = CreateConVar("soccer_ext_sprint", "1", "Stamina sprint like the CS2 server (set soccer_mod_sprint_enable 0).");
	gRadar = CreateConVar("soccer_ext_radar", "1", "Show every player on the radar.");
	gCookie = new Cookie("soccer_ext_sprint", "Sprint: hold, hud, chat", CookieAccess_Private);

	RegConsoleCmd("sm_sprint", Cmd_Sprint, "Start/stop sprinting.");
	RegConsoleCmd("sm_sprint_settings", Cmd_SprintSettings, "Sprint control and display.");
	RegConsoleCmd("sm_sprintset", Cmd_SprintSettings, "Sprint control and display.");
	RegConsoleCmd("sm_t", Cmd_Team, "Join the Terrorists (outside a match).");
	RegConsoleCmd("sm_ct", Cmd_Team, "Join the Counter-Terrorists (outside a match).");
	RegConsoleCmd("sm_afk", Cmd_Team, "Go to spectators (outside a match).");
	RegConsoleCmd("sm_brb", Cmd_Team, "Go to spectators (outside a match).");
	RegConsoleCmd("sm_kill", Cmd_Kill, "Respawn yourself.");
	RegConsoleCmd("sm_top", Cmd_Top, "Ranking menu.");
	RegConsoleCmd("sm_top50", Cmd_Top, "Ranking menu.");
	RegConsoleCmd("sm_yellowcard", Cmd_Card, "Referee: yellow card.");
	RegConsoleCmd("sm_redcard", Cmd_Card, "Referee: red card.");
	RegConsoleCmd("sm_uncard", Cmd_Card, "Referee: clear a player's cards.");
	RegConsoleCmd("sm_uncardall", Cmd_UncardAll, "Referee: clear all cards.");
	RegConsoleCmd("sm_refscore", Cmd_RefScore, "Referee: add|remove ct|t, or reset.");
	RegConsoleCmd("sm_teamname", Cmd_TeamName, "Match admin: ct|t <name>.");

	for (int i = 1; i <= MaxClients; i++) if (IsClientInGame(i)) { OnClientPutInServer(i); if (AreClientCookiesCached(i)) OnClientCookiesCached(i); }
}

public void OnAllPluginsLoaded() { gBridge = LibraryExists("somoe19_bridge"); }
public void OnLibraryAdded(const char[] name) { if (StrEqual(name, "somoe19_bridge")) gBridge = true; }
public void OnLibraryRemoved(const char[] name) { if (StrEqual(name, "somoe19_bridge")) gBridge = false; }

public void OnMapStart()
{
	PrecacheSound("player/suit_sprint.wav");
	gLibero[2] = gLibero[3] = 0;
	for (int i = 1; i <= MaxClients; i++) Reset(i);
	int res = FindEntityByClassname(-1, "cs_player_manager");
	if (res != -1) SDKHook(res, SDKHook_ThinkPost, RadarThink);
}

public void OnPluginEnd() { for (int i = 1; i <= MaxClients; i++) if (IsClientInGame(i)) Speed(i, 1.0); }

public void OnClientPutInServer(int client)
{
	Reset(client);
	gHold[client] = false; gHud[client] = 1; gChat[client] = false;
}

public void OnClientCookiesCached(int client)
{
	char v[16];
	gCookie.Get(client, v, sizeof(v));
	if (strlen(v) != 3) return;
	gHold[client] = v[0] == '1';
	gHud[client] = v[1] >= '0' && v[1] <= '2' ? view_as<int>(v[1]) - 48 : 1;
	gChat[client] = v[2] == '1';
}

void SavePrefs(int client)
{
	char v[16];
	Format(v, sizeof(v), "%d%d%d", gHold[client], gHud[client], gChat[client]);
	if (AreClientCookiesCached(client)) gCookie.Set(client, v);
}

void Reset(int client)
{
	gStamina[client] = 100.0; gRegenAt[client] = gLast[client] = gHudAt[client] = 0.0;
	gActive[client] = gExhausted[client] = gRelease[client] = gDown[client] = gFree[client] = gHudShown[client] = false;
}

// ---------------------------------------------------------------- sprint
bool TryStart(int client, float now)
{
	if (gActive[client] || (!gFree[client] && (gExhausted[client] || gStamina[client] <= 0.01 || now < gRegenAt[client]))) return false;
	return gActive[client] = true;
}

void Stop(int client, float now, bool exhausted = false)
{
	if (gActive[client] && !gFree[client]) gRegenAt[client] = now + 1.0;
	gActive[client] = false;
	if (exhausted) { gStamina[client] = 0.0; gExhausted[client] = gRelease[client] = true; }
}

void Input(int client, float now, bool down)
{
	if (gRelease[client] && !down) gRelease[client] = false;
	if (down && !gDown[client] && !gRelease[client])
	{
		if (!gHold[client] && gActive[client]) Stop(client, now); else TryStart(client, now);
	}
	else if (gHold[client] && !down && gDown[client] && gActive[client]) Stop(client, now);
	gDown[client] = down;
}

void Update(int client, float now, bool free)
{
	float dt = gLast[client] == 0.0 ? 0.0 : now - gLast[client];
	if (dt < 0.0) dt = 0.0; else if (dt > 0.25) dt = 0.25;
	gLast[client] = now;
	if (gActive[client] && !gFree[client])
	{
		gStamina[client] -= 100.0 / 3.0 * dt;
		if (gStamina[client] <= 0.001) Stop(client, now, true);
	}
	else if (!gActive[client] && now >= gRegenAt[client] && gStamina[client] < 100.0)
	{
		gStamina[client] += 100.0 / 7.5 * dt;
		if (gStamina[client] >= 99.999) { gStamina[client] = 100.0; gExhausted[client] = false; }
	}
	if (free == gFree[client]) return;
	gFree[client] = free;
	if (free && gExhausted[client]) gRelease[client] = false;
	if (!free && gActive[client] && (gExhausted[client] || gStamina[client] <= 0.01 || now < gRegenAt[client]))
	{
		gActive[client] = false; gRelease[client] = true;
	}
}

void Speed(int client, float value)
{
	if (GetEntPropFloat(client, Prop_Data, "m_flLaggedMovementValue") != value)
		SetEntPropFloat(client, Prop_Data, "m_flLaggedMovementValue", value);
}

bool Playing(int client) { return IsClientInGame(client) && IsPlayerAlive(client) && GetClientTeam(client) > 1; }

public void OnGameFrame()
{
	if (!gBridge || !gSprintOn.BoolValue) return;
	int phase = SM19_Phase();
	bool boxes = phase <= 1;
	if (GetGameTickCount() % 4 == 0) UpdateLiberos(boxes);
	float now = GetGameTime();
	for (int i = 1; i <= MaxClients; i++)
	{
		if (!IsClientInGame(i)) continue;
		if (!Playing(i)) { if (gActive[i]) Reset(i); continue; }
		bool box = boxes && InKeeperBox(i), libero = boxes && gLibero[GetClientTeam(i)] == i;
		bool was = gActive[i], tired = gExhausted[i];
		Update(i, now, box || libero);
		if (phase == 2 || phase == 4) Stop(i, now);
		else Input(i, now, (GetClientButtons(i) & IN_USE) != 0);
		if (gActive[i]) Speed(i, !gFree[i] ? SPEED : (box ? SPEED_KEEPER : SPEED_LIBERO));
		else if (was) Speed(i, 1.0);
		if (!was && gActive[i] && !IsFakeClient(i)) EmitSoundToClient(i, "player/suit_sprint.wav", SOUND_FROM_PLAYER, SNDCHAN_AUTO, SNDLEVEL_NORMAL, SND_NOFLAGS, 0.8);
		if (gChat[i])
		{
			if (was != gActive[i]) PrintToChat(i, "%s %s", TAG, gActive[i] ? "Sprint active." : (gExhausted[i] ? "Sprint exhausted: wait for 100%%." : "Sprint stopped; recovery in 1s."));
			if (tired && !gExhausted[i]) PrintToChat(i, "%s Sprint fully recharged.", TAG);
		}
		if (now >= gHudAt[i] || now < gHudAt[i] - 1.0) { gHudAt[i] = now + 0.1; Bar(i); }
	}
}

void Bar(int client)
{
	if (IsFakeClient(client) || gHud[client] == 2) return;
	bool show = gHud[client] == 0 || gActive[client] || gStamina[client] < 100.0;
	if (!show)
	{
		if (gHudShown[client]) { ShowHudText(client, 5, ""); gHudShown[client] = false; }
		return;
	}
	// the timer of SoMoE-19: same text, channel, place and colour, with the values of this sprint
	float xy[2], left; int rgb[3];
	if (SM19_SprintHud(client, xy, rgb)) return; // he is moving the timer right now
	char text[32];
	if (gFree[client] && gActive[client]) text = "Sprinting";
	else if (gActive[client]) Format(text, sizeof(text), "Sprinting: %.1f ", gStamina[client] * 0.03);
	else if (gStamina[client] < 100.0)
	{
		left = (100.0 - gStamina[client]) * 0.075;
		if (gRegenAt[client] > GetGameTime()) left += gRegenAt[client] - GetGameTime();
		Format(text, sizeof(text), "%s: %.1f ", gExhausted[client] ? "Cooldown" : "Recovery", left);
	}
	else text = "Sprint ready";
	if (xy[0] == 0.0 && xy[1] == 0.0) { xy[0] = xy[1] = 0.8; rgb = { 255, 140, 0 }; }
	SetHudTextParams(xy[0], xy[1], 0.2, rgb[0], rgb[1], rgb[2], 255, 0, 0.0, 0.0, 0.0);
	ShowHudText(client, 5, text);
	gHudShown[client] = true;
}

bool InKeeperBox(int client)
{
	if (!SM19_IsKeeper(client)) return false;
	float lo[3], hi[3], p[3];
	if (!SM19_GKBox(GetClientTeam(client), lo, hi)) return false;
	GetClientAbsOrigin(client, p);
	return p[0] >= lo[0] && p[0] <= hi[0] && p[1] >= lo[1] && p[1] <= hi[1] && p[2] >= lo[2] - 2.0 && p[2] <= hi[2];
}

void UpdateLiberos(bool allowed)
{
	for (int team = 2; team <= 3; team++)
	{
		int old = gLibero[team], best = 0, keeper = 0;
		float lo[3], hi[3], p[3], bestDepth = 99999.0, oldDepth = 99999.0;
		gLibero[team] = 0;
		if (!allowed || !SM19_GKBox(team, lo, hi)) continue;
		float side = lo[1] + hi[1] < 0.0 ? 1.0 : -1.0; // +1: defends negative y
		for (int i = 1; i <= MaxClients; i++) if (Playing(i) && GetClientTeam(i) == team && SM19_IsKeeper(i)) { keeper = i; break; }
		if (!keeper) continue;
		GetClientAbsOrigin(keeper, p);
		float kd = PITCH_Y + side * p[1]; if (kd < 0.0) kd = 0.0;
		for (int i = 1; i <= MaxClients; i++)
		{
			if (i == keeper || !Playing(i) || GetClientTeam(i) != team) continue;
			GetClientAbsOrigin(i, p);
			if (FloatAbs(p[0]) > PITCH_X || FloatAbs(p[1]) > PITCH_Y || side * p[1] > 0.0) continue;
			float d = PITCH_Y + side * p[1];
			if (d >= kd - (i == old ? 0.0 : 16.0)) continue;
			if (i == old) oldDepth = d;
			if (d < bestDepth) { bestDepth = d; best = i; }
		}
		gLibero[team] = oldDepth <= bestDepth + 32.0 && oldDepth < 99998.0 ? old : best;
	}
}

public Action Cmd_Sprint(int client, int args)
{
	if (!client || !Playing(client) || !gBridge) return Plugin_Handled;
	int phase = SM19_Phase();
	if (phase == 2 || phase == 4) return Plugin_Handled;
	if (gActive[client]) { Stop(client, GetGameTime()); Speed(client, 1.0); }
	else TryStart(client, GetGameTime());
	return Plugin_Handled;
}

public Action Cmd_SprintSettings(int client, int args) { if (client) SprintMenu(client); return Plugin_Handled; }

void SprintMenu(int client)
{
	static const char hud[][] = { "Always visible", "During activity", "Disabled" };
	Menu m = new Menu(SprintMenuH);
	char line[64];
	m.SetTitle("Soccer Mod - Sprint 2.0");
	Format(line, sizeof(line), "Control: %s", gHold[client] ? "Hold" : "Toggle"); m.AddItem("h", line);
	Format(line, sizeof(line), "Sprint timer: %s", hud[gHud[client]]); m.AddItem("d", line);
	Format(line, sizeof(line), "Chat messages: %s", gChat[client] ? "ON" : "OFF"); m.AddItem("c", line);
	m.AddItem("p", "Timer position and colour");
	m.AddItem("i", "How it works");
	m.Display(client, MENU_TIME_FOREVER);
}

public int SprintMenuH(Menu m, MenuAction a, int client, int choice)
{
	if (a == MenuAction_End) delete m;
	else if (a == MenuAction_Select)
	{
		switch (choice)
		{
			case 0: { gHold[client] = !gHold[client]; Stop(client, GetGameTime()); gRelease[client] = true; if (Playing(client)) Speed(client, 1.0); }
			case 1: { gHud[client] = (gHud[client] + 1) % 3; ShowHudText(client, 5, ""); }
			case 2: gChat[client] = !gChat[client];
			case 3: { SavePrefs(client); SM19_OpenMenu(client, 4); return 0; }
			case 4: PrintToChat(client, "%s 1.25x speed, 3s stamina. Recovery starts after 1s, full after 7.5s. Exhausted: wait for 100%%. Keeper (!gk): unlimited 1.175x in the own box.", TAG);
		}
		SavePrefs(client);
		SprintMenu(client);
	}
	return 0;
}

// ---------------------------------------------------------------- radar
public void RadarThink(int entity)
{
	if (!gRadar.BoolValue) return;
	for (int i = 1; i <= MaxClients; i++) if (Playing(i)) SetEntProp(entity, Prop_Send, "m_bPlayerSpotted", 1, 1, i);
}

// ---------------------------------------------------------------- commands
bool Admin(int client, const char[] module)
{
	if (gBridge && SM19_IsAdmin(client, module)) return true;
	ReplyToCommand(client, "[Soccer Mod] You are not allowed to use this command.");
	return false;
}

public Action Cmd_Team(int client, int args)
{
	if (!client || !gBridge) return Plugin_Handled;
	int phase = SM19_Phase();
	if (phase == 4) { ReplyToCommand(client, "[Soccer Mod] Team switching is locked during a cap fight."); return Plugin_Handled; }
	if (phase != 0) { ReplyToCommand(client, "[Soccer Mod] Team switching is locked while a match is running."); return Plugin_Handled; }
	char cmd[16];
	GetCmdArg(0, cmd, sizeof(cmd));
	int team = StrEqual(cmd, "sm_t") ? 2 : (StrEqual(cmd, "sm_ct") ? 3 : 1);
	if (GetClientTeam(client) == team) ReplyToCommand(client, "[Soccer Mod] You are already on that team.");
	else ChangeClientTeam(client, team);
	return Plugin_Handled;
}

public Action Cmd_Kill(int client, int args) { if (client && Playing(client)) ForcePlayerSuicide(client); return Plugin_Handled; }
public Action Cmd_Top(int client, int args) { if (client && gBridge) SM19_OpenMenu(client, 0); return Plugin_Handled; }

public Action Cmd_Card(int client, int args)
{
	if (!Admin(client, "referee")) return Plugin_Handled;
	char cmd[16], who[64];
	GetCmdArg(0, cmd, sizeof(cmd));
	if (args < 1) { if (client) SM19_OpenMenu(client, 2); else ReplyToCommand(client, "Usage: %s <player>", cmd); return Plugin_Handled; }
	GetCmdArgString(who, sizeof(who)); StripQuotes(who); TrimString(who);
	int target = FindTarget(client, who, false, false);
	if (target == -1) return Plugin_Handled;
	int kind = StrEqual(cmd, "sm_yellowcard") ? 1 : (StrEqual(cmd, "sm_redcard") ? 2 : 0);
	static const char text[][] = { "cleared the cards of", "gave a yellow card to", "gave a red card to", "gave a second yellow card to" };
	PrintToChatAll("%s %N %s %N.", TAG, client, text[SM19_Card(target, kind)], target);
	return Plugin_Handled;
}

public Action Cmd_UncardAll(int client, int args)
{
	if (!Admin(client, "referee")) return Plugin_Handled;
	SM19_Card(0, 0);
	PrintToChatAll("%s %N cleared all cards.", TAG, client);
	return Plugin_Handled;
}

int TeamArg(const char[] s) { return StrEqual(s, "ct", false) ? 3 : (StrEqual(s, "t", false) ? 2 : 0); }

public Action Cmd_RefScore(int client, int args)
{
	if (!Admin(client, "referee")) return Plugin_Handled;
	char a[16], b[16];
	GetCmdArg(1, a, sizeof(a)); GetCmdArg(2, b, sizeof(b));
	if (StrEqual(a, "reset", false)) { SM19_Score(0, 0); PrintToChatAll("%s %N reset the score.", TAG, client); return Plugin_Handled; }
	if (TeamArg(a)) { char t[16]; t = a; a = b; b = t; } // "ct add" and "add ct"
	int team = TeamArg(b), delta = StrEqual(a, "add", false) ? 1 : (StrEqual(a, "remove", false) ? -1 : 0);
	if (!team || !delta) { ReplyToCommand(client, "Usage: sm_refscore <add|remove> <ct|t> | reset"); return Plugin_Handled; }
	if (SM19_Score(team, delta)) PrintToChatAll("%s %N: %s one goal (%s).", TAG, client, delta > 0 ? "added" : "removed", team == 3 ? "CT" : "T");
	return Plugin_Handled;
}

public Action Cmd_TeamName(int client, int args)
{
	if (!Admin(client, "match")) return Plugin_Handled;
	char a[8], name[64];
	GetCmdArg(1, a, sizeof(a));
	GetCmdArgString(name, sizeof(name));
	int team = TeamArg(a), at = FindCharInString(name, ' ');
	if (!team || at == -1) { ReplyToCommand(client, "Usage: sm_teamname <ct|t> <name>"); return Plugin_Handled; }
	strcopy(name, sizeof(name), name[at + 1]);
	StripQuotes(name); TrimString(name); ReplaceString(name, sizeof(name), "%", "");
	if (strlen(name) < 1 || strlen(name) > 15) { ReplyToCommand(client, "[Soccer Mod] 1 to 15 characters."); return Plugin_Handled; }
	SM19_TeamName(team, name);
	PrintToChatAll("%s %s is now called %s.", TAG, team == 3 ? "CT" : "T", name);
	return Plugin_Handled;
}
