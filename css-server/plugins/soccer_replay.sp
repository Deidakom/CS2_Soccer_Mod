// SoccerMod CS:S: !ball_target and !ball_replay like the CS2 training coach. Only watches the ball.
#include <sourcemod>
#include <sdktools>
#include <somoe19_bridge>
#pragma semicolon 1
#pragma newdecls required
#define TAG "\x04[Soccer Mod]\x01"
#define RADIUS 48.0
#define LIFT 16.0

public Plugin myinfo = { name = "SoccerMod CS:S shot replay", author = "Natsu", description = "Shot path and practice target", version = "1.0" };

ArrayList gPath[MAXPLAYERS + 1];
int gBall[MAXPLAYERS + 1], gHits[MAXPLAYERS + 1], gTries[MAXPLAYERS + 1], gNext[MAXPLAYERS + 1], gBeam;
float gStart[MAXPLAYERS + 1], gGoal[MAXPLAYERS + 1][3], gDir[MAXPLAYERS + 1][3];
bool gTarget[MAXPLAYERS + 1], gWall[MAXPLAYERS + 1], gBounced[MAXPLAYERS + 1], gDone[MAXPLAYERS + 1];

public void OnPluginStart()
{
	for (int i = 0; i <= MAXPLAYERS; i++) gPath[i] = new ArrayList(3);
	RegConsoleCmd("sm_ball_target", Cmd_Target, "Training: target at the crosshair; optional wall or off.");
	RegConsoleCmd("sm_ball_replay", Cmd_Replay, "Training: show your last shot path for eight seconds.");
}
public void OnMapStart() { gBeam = PrecacheModel("materials/sprites/laserbeam.vmt"); for (int i = 1; i <= MaxClients; i++) Clear(i); }
public void OnClientPutInServer(int client) { Clear(client); }
public void SM19_OnMatchStart() { for (int i = 1; i <= MaxClients; i++) Clear(i); }
void Clear(int c) { gPath[c].Clear(); gTarget[c] = false; gHits[c] = gTries[c] = 0; gBall[c] = INVALID_ENT_REFERENCE; }

bool Coach(int client)
{
	if (client && IsPlayerAlive(client) && SM19_Phase() == 0 && SM19_IsAdmin(client, "training")) return true;
	ReplyToCommand(client, "[Soccer Mod] Needs training access, a living player and no active match.");
	return false;
}

void Line(int client, const float a[3], const float b[3], const int color[4])
{
	TE_SetupBeamPoints(a, b, gBeam, 0, 0, 0, 8.0, 2.0, 2.0, 1, 0.0, color, 0);
	if (!IsFakeClient(client)) TE_SendToClient(client);
}
void DrawTarget(int client)
{
	float a[3], b[3];
	for (int k = 0; k < 3; k++) { a = gGoal[client]; b = a; a[k] -= RADIUS; b[k] += RADIUS; Line(client, a, b, { 60, 255, 60, 255 }); }
}

public Action Cmd_Target(int client, int args)
{
	if (!Coach(client)) return Plugin_Handled;
	char a[8]; GetCmdArg(1, a, sizeof(a));
	if (StrEqual(a, "off", false)) { gTarget[client] = false; ReplyToCommand(client, "[Soccer Mod] Practice target cleared."); return Plugin_Handled; }
	float eye[3], ang[3];
	GetClientEyePosition(client, eye); GetClientEyeAngles(client, ang);
	Handle t = TR_TraceRayFilterEx(eye, ang, MASK_SOLID, RayType_Infinite, NoPlayers, client);
	bool hit = TR_DidHit(t); if (hit) TR_GetEndPosition(gGoal[client], t);
	delete t;
	if (!hit) return Plugin_Handled;
	gGoal[client][2] += LIFT;
	gTarget[client] = true; gWall[client] = StrEqual(a, "wall", false); gHits[client] = gTries[client] = 0;
	DrawTarget(client);
	ReplyToCommand(client, "[Soccer Mod] Target radius 48; %s. !ball_replay shows the path of your last shot.", gWall[client] ? "wall pass" : "direct shot");
	return Plugin_Handled;
}
public bool NoPlayers(int entity, int mask, int client) { return entity == 0 || entity > MaxClients; }

public Action Cmd_Replay(int client, int args)
{
	if (!Coach(client)) return Plugin_Handled;
	int n = gPath[client].Length;
	if (n < 2) { ReplyToCommand(client, "[Soccer Mod] Kick the ball first."); return Plugin_Handled; }
	int stride = (n - 1 + 23) / 24, lines; float a[3], b[3];
	for (int i = 0; i < n - 1; i += stride)
	{
		gPath[client].GetArray(i, a); gPath[client].GetArray(i + stride < n ? i + stride : n - 1, b); Line(client, a, b, { 0, 255, 255, 255 }); lines++;
	}
	if (gTarget[client]) DrawTarget(client);
	if (IsFakeClient(client)) { gPath[client].GetArray(0, a); LogMessage("bot test: %d samples %d lines from %.0f %.0f %.0f to %.0f %.0f %.0f target %.0f %.0f %.0f score %d/%d wall=%d", n, lines, a[0], a[1], a[2], b[0], b[1], b[2], gGoal[client][0], gGoal[client][1], gGoal[client][2], gHits[client], gTries[client], gBounced[client]); }
	ReplyToCommand(client, "[Soccer Mod] Last shot path: %d samples, %d lines. Target score: %d/%d.", n, lines, gHits[client], gTries[client]);
	return Plugin_Handled;
}

public void SM19_OnHit(int client, int ball)
{
	if (SM19_Phase() != 0 || !SM19_IsAdmin(client, "training")) return;
	float p[3]; GetEntPropVector(ball, Prop_Data, "m_vecAbsOrigin", p);
	gPath[client].Clear(); gPath[client].PushArray(p); gBall[client] = EntIndexToEntRef(ball);
	gStart[client] = GetGameTime(); gNext[client] = GetGameTickCount() + 4; gBounced[client] = gDone[client] = false; gDir[client][0] = gDir[client][1] = 0.0;
	if (gTarget[client]) { gTries[client]++; DrawTarget(client); }
}

public void OnGameFrame()
{
	int tick = GetGameTickCount();
	for (int c = 1; c <= MaxClients; c++)
	{
		if (gBall[c] == INVALID_ENT_REFERENCE || tick < gNext[c] || !IsClientInGame(c)) continue;
		int b = EntRefToEntIndex(gBall[c]);
		if (b < 1 || GetGameTime() - gStart[c] > 5.0 || GetGameTime() < gStart[c]) { gBall[c] = INVALID_ENT_REFERENCE; continue; }
		float p[3], last[3], d[3];
		GetEntPropVector(b, Prop_Data, "m_vecAbsOrigin", p); gPath[c].GetArray(gPath[c].Length - 1, last);
		if (GetVectorDistance(p, last) > 400.0) { gBall[c] = INVALID_ENT_REFERENCE; continue; } // ball was reset
		gPath[c].PushArray(p); gNext[c] = tick + 4;
		MakeVectorFromPoints(last, p, d); d[2] = 0.0;
		if (NormalizeVector(d, d) > 2.0) { if (GetVectorLength(gDir[c]) > 0.5 && GetVectorDotProduct(d, gDir[c]) < 0.93 && AtBoards(last, p)) gBounced[c] = true; gDir[c] = d; }
		if (!gTarget[c] || gDone[c] || (gWall[c] && !gBounced[c]) || Distance(last, p, gGoal[c]) > RADIUS) continue;
		gDone[c] = true; gHits[c]++;
		PrintToChat(c, "%s Target hit! %d/%d", TAG, gHits[c], gTries[c]);
	}
}
// both maps: boards beyond x 1080 / y 1330
bool AtBoards(const float a[3], const float b[3]) { return FloatAbs(a[0]) > 1080.0 || FloatAbs(b[0]) > 1080.0 || FloatAbs(a[1]) > 1330.0 || FloatAbs(b[1]) > 1330.0; }

float Distance(const float a[3], const float b[3], const float p[3])
{
	float ab[3], ap[3], q[3]; MakeVectorFromPoints(a, b, ab); MakeVectorFromPoints(a, p, ap);
	float len = GetVectorDotProduct(ab, ab), t = len > 0.0 ? GetVectorDotProduct(ap, ab) / len : 0.0;
	if (t < 0.0) t = 0.0; else if (t > 1.0) t = 1.0;
	for (int k = 0; k < 3; k++) q[k] = a[k] + ab[k] * t;
	return GetVectorDistance(q, p);
}
