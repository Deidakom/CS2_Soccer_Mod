// SoccerMod CS:S: ELO ranking with the rules of the CS2 server. Own SQLite file data/sqlite/soccer_elo.sq3.
#include <sourcemod>
#include <cstrike>
#include <somoe19_bridge>
#include <elo_math>
#pragma semicolon 1
#pragma newdecls required

#define TAG "\x04[ELO]\x01"
#define ST_GAMES 0
#define ST_GOALS 1
#define ST_ASSISTS 2
#define ST_SAVES 3
#define ST_PASSES 4
#define ST_INTER 5
#define ST_HITS 6
#define ST_OWN 7

public Plugin myinfo = { name = "SoccerMod CS:S ELO", author = "Natsu", description = "Ranked 5v5/6v6 like the CS2 server", version = "1.0" };

enum struct P
{
	char id[32];
	char name[MAX_NAME_LENGTH];
	char nick[MAX_NAME_LENGTH];
	float rating;
	int games;
	int wins;
	int losses;
	int points;
	int s[8];
}

static const char gKeys[][] = { "", "goals", "assists", "saves", "passes", "interceptions", "hits", "own_goals" };
Database gDb;
ArrayList gPlayers, gPublic;          // P; gPublic mirrors SoMoE's public statistics (read only)
float gPickGap = 6.0; int gSwapGap = 5;
ConVar gTest;                         // counts bots as players, only for tests
char gRoster[MAXPLAYERS + 1][32]; int gRosterTeam[MAXPLAYERS + 1], gRosterCount; bool gRated;
ArrayList gProtected; bool gFirstTaken[4];
bool gVote; int gVoteA[3], gVoteB[3], gVoteOptions, gVotes[4]; bool gVoted[MAXPLAYERS + 1]; Handle gVoteTimer;
char gView[MAXPLAYERS + 1][32]; bool gViewRanked[MAXPLAYERS + 1]; int gFrom[MAXPLAYERS + 1]; // 0 menu, 1 list
char gRename[MAXPLAYERS + 1][32];

public void OnPluginStart()
{
	gPlayers = new ArrayList(sizeof(P)); gPublic = new ArrayList(sizeof(P)); gProtected = new ArrayList(ByteCountToCells(32));
	gTest = CreateConVar("soccer_elo_test", "0", "Tests only: rate bots too.", FCVAR_DONTRECORD);
	RegConsoleCmd("sm_elo", Cmd_Elo, "ELO ranking menu.");
	RegAdminCmd("sm2elo_config", Cmd_Config, ADMFLAG_CONFIG, "firstpickgap <percent> | swapgap <goals>");
	RegServerCmd("soccer_elo_vote", Cmd_TestVote, "Tests only: <client> <option, -1 keep>");
	HookEvent("player_disconnect", Ev_Disconnect);

	char err[256];
	gDb = SQLite_UseDatabase("soccer_elo", err, sizeof(err));
	if (gDb == null) SetFailState("ELO database: %s", err);
	gDb.SetCharset("utf8");
	Exec("CREATE TABLE IF NOT EXISTS elo_players (id TEXT PRIMARY KEY, steamid64 TEXT, name TEXT, nick TEXT DEFAULT '', rating REAL, games INTEGER DEFAULT 0, wins INTEGER DEFAULT 0, losses INTEGER DEFAULT 0, points INTEGER DEFAULT 0, goals INTEGER DEFAULT 0, assists INTEGER DEFAULT 0, saves INTEGER DEFAULT 0, passes INTEGER DEFAULT 0, interceptions INTEGER DEFAULT 0, hits INTEGER DEFAULT 0, own_goals INTEGER DEFAULT 0)");
	Exec("CREATE TABLE IF NOT EXISTS elo_names (id TEXT, name TEXT, admin INTEGER, first INTEGER, last INTEGER, changed_by TEXT DEFAULT '')");
	Exec("CREATE TABLE IF NOT EXISTS elo_log (utc INTEGER, id TEXT, before REAL, after REAL, reason TEXT)");
	Exec("CREATE TABLE IF NOT EXISTS elo_settings (key TEXT PRIMARY KEY, value REAL)");
	DBResultSet r = SQL_Query(gDb, "SELECT id, name, nick, rating, games, wins, losses, points, goals, assists, saves, passes, interceptions, hits, own_goals FROM elo_players");
	if (r == null) { SQL_GetError(gDb, err, sizeof(err)); SetFailState("ELO database: %s", err); }
	while (r.FetchRow())
	{
		P p;
		r.FetchString(0, p.id, sizeof(p.id)); r.FetchString(1, p.name, sizeof(p.name)); r.FetchString(2, p.nick, sizeof(p.nick));
		p.rating = r.FetchFloat(3); p.games = r.FetchInt(4); p.wins = r.FetchInt(5); p.losses = r.FetchInt(6); p.points = r.FetchInt(7);
		p.s[ST_GAMES] = p.games;
		for (int k = 1; k < 8; k++) p.s[k] = r.FetchInt(7 + k);
		gPlayers.PushArray(p);
	}
	delete r;
	r = SQL_Query(gDb, "SELECT key, value FROM elo_settings");
	while (r != null && r.FetchRow())
	{
		char k[32]; r.FetchString(0, k, sizeof(k));
		if (StrEqual(k, "firstpickgap")) gPickGap = r.FetchFloat(1); else if (StrEqual(k, "swapgap")) gSwapGap = r.FetchInt(1);
	}
	delete r;
	for (int i = 1; i <= MaxClients; i++) if (IsClientInGame(i) && IsClientAuthorized(i)) OnClientPostAdminCheck(i);
}

void Exec(const char[] q) { if (!SQL_FastQuery(gDb, q)) { char e[256]; SQL_GetError(gDb, e, sizeof(e)); SetFailState("ELO database: %s", e); } }
public void Done(Database db, DBResultSet r, const char[] error, any data) { if (error[0]) LogError("ELO database: %s", error); }

public void OnMapStart() { gRated = false; gRosterCount = 0; EndCap(); StopVote(); }

// ---------------------------------------------------------------- players
bool Id(int client, char[] id, int max)
{
	if (client < 1 || !IsClientInGame(client) || IsClientSourceTV(client)) return false;
	if (IsFakeClient(client)) { if (!gTest.BoolValue) return false; Format(id, max, "BOT:%N", client); return true; }
	return GetClientAuthId(client, AuthId_Engine, id, max) && strncmp(id, "STEAM_", 6) == 0 && !StrEqual(id, "STEAM_ID_PENDING");
}

int Find(ArrayList list, const char[] id)
{
	P p;
	for (int i = 0; i < list.Length; i++) { list.GetArray(i, p); if (StrEqual(p.id, id)) return i; }
	return -1;
}

int Need(const char[] id, const char[] name = "")
{
	int i = Find(gPlayers, id);
	if (i != -1) return i;
	P p; strcopy(p.id, sizeof(p.id), id); strcopy(p.name, sizeof(p.name), name); p.rating = ELO_START;
	i = gPlayers.PushArray(p);
	char q[256];
	gDb.Format(q, sizeof(q), "INSERT OR IGNORE INTO elo_players (id, name, rating) VALUES ('%s', '%s', %.1f)", id, name, ELO_START);
	gDb.Query(Done, q);
	return i;
}

float Rating(const char[] id) { int i = Find(gPlayers, id); if (i == -1) return ELO_START; P p; gPlayers.GetArray(i, p); return p.rating; }

void Label(P p, char[] out, int max)
{
	if (p.nick[0]) Format(out, max, "(%s) %s", p.nick, p.name); else strcopy(out, max, p.name[0] ? p.name : p.id);
}

int Client(const char[] id)
{
	char other[32];
	for (int i = 1; i <= MaxClients; i++) if (IsClientInGame(i) && Id(i, other, sizeof(other)) && StrEqual(id, other)) return i;
	return 0;
}

public void OnClientPutInServer(int client) { gRename[client][0] = gView[client][0] = 0; gVoted[client] = false; }

public void OnClientPostAdminCheck(int client)
{
	char id[32], id64[32], name[MAX_NAME_LENGTH], q[512];
	if (!Id(client, id, sizeof(id)) || IsFakeClient(client)) return;
	GetClientName(client, name, sizeof(name));
	int i = Need(id, name), now = GetTime();
	P p; gPlayers.GetArray(i, p); p.name = name; gPlayers.SetArray(i, p);
	GetClientAuthId(client, AuthId_SteamID64, id64, sizeof(id64));
	gDb.Format(q, sizeof(q), "UPDATE elo_players SET name = '%s', steamid64 = '%s' WHERE id = '%s'", name, id64, id); gDb.Query(Done, q);
	gDb.Format(q, sizeof(q), "UPDATE elo_names SET last = %d WHERE id = '%s' AND name = '%s' AND admin = 0", now, id, name); gDb.Query(Done, q);
	gDb.Format(q, sizeof(q), "INSERT INTO elo_names (id, name, admin, first, last) SELECT '%s', '%s', 0, %d, %d WHERE NOT EXISTS (SELECT 1 FROM elo_names WHERE id = '%s' AND name = '%s' AND admin = 0)", id, name, now, now, id, name); gDb.Query(Done, q);
	gDb.Format(q, sizeof(q), "DELETE FROM elo_names WHERE id = '%s' AND admin = 0 AND rowid NOT IN (SELECT rowid FROM elo_names WHERE id = '%s' AND admin = 0 ORDER BY last DESC LIMIT 20)", id, id); gDb.Query(Done, q);
}

void Change(int index, float after, const char[] reason)
{
	P p; gPlayers.GetArray(index, p);
	char q[256];
	gDb.Format(q, sizeof(q), "INSERT INTO elo_log VALUES (%d, '%s', %.3f, %.3f, '%s')", GetTime(), p.id, p.rating, after, reason); gDb.Query(Done, q);
	p.rating = after; gPlayers.SetArray(index, p);
	gDb.Format(q, sizeof(q), "UPDATE elo_players SET rating = %.3f WHERE id = '%s'", after, p.id); gDb.Query(Done, q);
	gDb.Query(Done, "DELETE FROM elo_log WHERE rowid NOT IN (SELECT rowid FROM elo_log ORDER BY rowid DESC LIMIT 500)");
}

// ---------------------------------------------------------------- match
public void SM19_OnMatchStart()
{
	int n[4]; char id[32];
	StopVote(); gRosterCount = 0;
	for (int i = 1; i <= MaxClients; i++)
	{
		if (!IsClientInGame(i) || GetClientTeam(i) < 2 || !Id(i, id, sizeof(id))) continue;
		strcopy(gRoster[gRosterCount], 32, id); gRosterTeam[gRosterCount++] = GetClientTeam(i); n[GetClientTeam(i)]++;
	}
	gRated = Elo_Rated(n[3], n[2]);
	PrintToChatAll(gRated ? "%s Ranked match (%dv%d) - ratings change at full time." : "%s Unranked match (%dv%d) - only 5v5 and 6v6 are rated.", TAG, n[3], n[2]);
	LogMessage("match start ct=%d t=%d rated=%d", n[3], n[2], gRated);
}

public void SM19_OnMatchEnd(int reason, int ct, int t)
{
	bool rated = gRated;
	gRated = false; StopVote(); EndCap();
	if (!rated || reason == 2) return;
	if (reason == 1 || ct == t) { PrintToChatAll("%s %s - ratings unchanged.", TAG, reason == 1 ? "Forfeit" : "Draw"); return; }
	int winner = ct > t ? 3 : 2, n[4]; float avg[4], pts[4];
	for (int i = 0; i < gRosterCount; i++)
	{
		int team = gRosterTeam[i];
		n[team]++; avg[team] += Rating(gRoster[i]); pts[team] += float(Stat(gRoster[i], "points"));
	}
	if (!n[2] || !n[3]) return;
	for (int k = 2; k <= 3; k++) { avg[k] /= n[k]; pts[k] /= n[k]; }
	for (int i = 0; i < gRosterCount; i++)
	{
		int team = gRosterTeam[i], points = Stat(gRoster[i], "points"), at = Need(gRoster[i]);
		bool won = team == winner;
		P p; gPlayers.GetArray(at, p);
		float before = p.rating, delta = Elo_Delta(avg[team], avg[5 - team], won, float(points), pts[team]);
		p.games++; p.s[ST_GAMES]++; if (won) p.wins++; else p.losses++;
		p.points += points;
		for (int k = 1; k < 8; k++) p.s[k] += Stat(gRoster[i], gKeys[k]);
		gPlayers.SetArray(at, p);
		char q[512];
		gDb.Format(q, sizeof(q), "UPDATE elo_players SET games = %d, wins = %d, losses = %d, points = %d, goals = %d, assists = %d, saves = %d, passes = %d, interceptions = %d, hits = %d, own_goals = %d WHERE id = '%s'",
			p.games, p.wins, p.losses, p.points, p.s[1], p.s[2], p.s[3], p.s[4], p.s[5], p.s[6], p.s[7], p.id);
		gDb.Query(Done, q);
		Change(at, before + delta, won ? "match win" : "match loss");
		int c = Client(gRoster[i]);
		if (c) PrintToChat(c, "%s %s: %.0f -> %.0f (%s%.0f)", TAG, won ? "Win" : "Loss", before, before + delta, delta >= 0.0 ? "+" : "", delta);
	}
	LogMessage("match rated %d:%d avg ct=%.1f t=%.1f", ct, t, avg[3], avg[2]);
}

int Stat(const char[] id, const char[] key) { return SM19_Stat(strncmp(id, "BOT:", 4) == 0 ? "BOT" : id, key); }

public void Ev_Disconnect(Event e, const char[] name, bool silent)
{
	char why[128]; e.GetString("reason", why, sizeof(why));
	if (!gRated || StrContains(why, "AFK", false) == -1) return;
	gRated = false;
	PrintToChatAll("%s This match is no longer rated (AFK kick).", TAG);
}

// ---------------------------------------------------------------- cap
void EndCap() { gProtected.Clear(); gFirstTaken[2] = gFirstTaken[3] = false; }

public int SM19_OnFirstPick(int ct, int t)
{
	char a[32], b[32];
	EndCap();
	if (!Id(ct, a, sizeof(a)) || !Id(t, b, sizeof(b))) return 0;
	gProtected.PushString(a); gProtected.PushString(b);
	float ra = Rating(a), rb = Rating(b), gap = Elo_Gap(ra, rb);
	if (gap <= gPickGap)
	{
		PrintToChatAll("%s CT ELO %.0f vs T ELO %.0f (%.1f%% apart, within %.1f%%) - the cap fight decides the first pick.", TAG, ra, rb, gap, gPickGap);
		return 0;
	}
	PrintToChatAll("%s CT ELO %.0f vs T ELO %.0f - the %s cap has the lower ELO and picks first.", TAG, ra, rb, ra < rb ? "CT" : "T");
	LogMessage("first pick ct=%.0f t=%.0f gap=%.1f", ra, rb, gap);
	return ra < rb ? 3 : 2;
}

public void SM19_OnCapPick(int team, int target)
{
	char id[32];
	if (gFirstTaken[team] || !Id(target, id, sizeof(id))) return;
	gFirstTaken[team] = true; gProtected.PushString(id);
}

public void SM19_OnPickLabel(int client, char[] name, int max)
{
	char id[32];
	if (Id(client, id, sizeof(id))) Format(name, max, "%s (%.0f)", name, Rating(id));
}

// ---------------------------------------------------------------- half-time swap vote
public void SM19_OnHalftime(float seconds, int ct, int t)
{
	int gap = ct > t ? ct - t : t - ct;
	if (gRosterCount == 0 || gap < gSwapGap) return;
	int side[4][MAXPLAYERS + 1], n[4]; float r[MAXPLAYERS + 1], sum[4]; char id[MAXPLAYERS + 1][32];
	for (int i = 1; i <= MaxClients; i++)
	{
		if (!IsClientInGame(i) || GetClientTeam(i) < 2 || !Id(i, id[i], 32)) continue;
		int team = GetClientTeam(i);
		r[i] = Rating(id[i]); sum[team] += r[i]; side[team][n[team]++] = i;
	}
	StopVote();
	float best[3];
	for (int a = 0; a < n[3]; a++) for (int b = 0; b < n[2]; b++)
	{
		int x = side[3][a], y = side[2][b];
		if (gProtected.FindString(id[x]) != -1 || gProtected.FindString(id[y]) != -1) continue;
		if (!gTest.BoolValue && !(SM19_Positions(id[x]) & SM19_Positions(id[y]))) continue;
		float g = FloatAbs((sum[3] - r[x] + r[y]) - (sum[2] - r[y] + r[x]));
		int at = gVoteOptions;
		while (at > 0 && g < best[at - 1]) at--;
		if (at > 2) continue;
		for (int k = (gVoteOptions < 2 ? gVoteOptions : 2); k > at; k--) { best[k] = best[k - 1]; gVoteA[k] = gVoteA[k - 1]; gVoteB[k] = gVoteB[k - 1]; }
		best[at] = g; gVoteA[at] = GetClientUserId(x); gVoteB[at] = GetClientUserId(y);
		if (gVoteOptions < 3) gVoteOptions++;
	}
	if (!gVoteOptions) return;
	gVote = true;
	float time = seconds - 2.0; if (time < 5.0) time = 5.0; else if (time > 20.0) time = 20.0;
	PrintToChatAll("%s Score gap is %d - players on the pitch vote on a swap to rebalance the teams (%.0fs).", TAG, gap, time);
	Menu m = new Menu(VoteH);
	char line[128], key[4];
	m.SetTitle("Swap players to rebalance the teams?");
	for (int k = 0; k < gVoteOptions; k++)
	{
		IntToString(k, key, sizeof(key));
		Format(line, sizeof(line), "Swap %N (CT) <-> %N (T)", GetClientOfUserId(gVoteA[k]), GetClientOfUserId(gVoteB[k])); m.AddItem(key, line);
	}
	m.AddItem("3", "Keep teams as they are"); m.ExitButton = false;
	int who[MAXPLAYERS + 1], total;
	for (int i = 1; i <= MaxClients; i++) if (IsClientInGame(i) && !IsFakeClient(i) && GetClientTeam(i) > 1) who[total++] = i;
	if (total) m.DisplayVote(who, total, RoundToFloor(time)); else delete m;
	gVoteTimer = CreateTimer(time, T_Tally, _, TIMER_FLAG_NO_MAPCHANGE);
	LogMessage("swap vote gap=%d options=%d", gap, gVoteOptions);
}

void CastVote(int client, int option)
{
	if (!gVote || gVoted[client] || GetClientTeam(client) < 2 || option < 0 || (option != 3 && option >= gVoteOptions)) return;
	gVoted[client] = true; gVotes[option]++;
	PrintToChat(client, "%s Vote registered.", TAG);
}

public int VoteH(Menu m, MenuAction a, int client, int choice)
{
	if (a == MenuAction_End) delete m;
	else if (a == MenuAction_Select) { char k[4]; m.GetItem(choice, k, sizeof(k)); CastVote(client, StringToInt(k)); }
	return 0;
}

public Action Cmd_TestVote(int args)
{
	char a[8], b[8]; GetCmdArg(1, a, sizeof(a)); GetCmdArg(2, b, sizeof(b));
	int c = StringToInt(a), o = StringToInt(b);
	if (gTest.BoolValue && c > 0 && c <= MaxClients && IsClientInGame(c)) CastVote(c, o < 0 ? 3 : o);
	return Plugin_Handled;
}

public Action T_Tally(Handle timer)
{
	gVoteTimer = null;
	if (!gVote) return Plugin_Stop;
	gVote = false;
	int best = 3, count = gVotes[3]; bool tie;
	for (int k = 0; k < gVoteOptions; k++)
	{
		if (gVotes[k] > count) { best = k; count = gVotes[k]; tie = false; }
		else if (gVotes[k] == count && count > 0) tie = true;
	}
	LogMessage("swap vote end %d/%d/%d keep=%d", gVotes[0], gVotes[1], gVotes[2], gVotes[3]);
	if (tie || best == 3 || count == 0) { PrintToChatAll("%s Vote result: teams stay as they are.", TAG); return Plugin_Stop; }
	int x = GetClientOfUserId(gVoteA[best]), y = GetClientOfUserId(gVoteB[best]);
	if (!x || !y || !IsClientInGame(x) || !IsClientInGame(y) || GetClientTeam(x) < 2 || GetClientTeam(y) < 2 || GetClientTeam(x) == GetClientTeam(y))
	{
		PrintToChatAll("%s Vote passed, but a player left - teams stay as they are.", TAG); return Plugin_Stop;
	}
	char ia[32], ib[32]; int ra = -1, rb = -1, tx = GetClientTeam(x), ty = GetClientTeam(y);
	Id(x, ia, sizeof(ia)); Id(y, ib, sizeof(ib));
	for (int i = 0; i < gRosterCount; i++) { if (StrEqual(gRoster[i], ia)) ra = i; if (StrEqual(gRoster[i], ib)) rb = i; }
	if (ra != -1 && rb != -1) { int s = gRosterTeam[ra]; gRosterTeam[ra] = gRosterTeam[rb]; gRosterTeam[rb] = s; }
	CS_SwitchTeam(x, ty); CS_SwitchTeam(y, tx);
	PrintToChatAll("%s Vote passed - %N and %N swap teams.", TAG, x, y);
	return Plugin_Stop;
}

void StopVote()
{
	gVote = false; gVoteOptions = 0; delete gVoteTimer;
	for (int k = 0; k < 4; k++) gVotes[k] = 0;
	for (int i = 1; i <= MaxClients; i++) gVoted[i] = false;
}

// ---------------------------------------------------------------- menus
bool Admin(int client) { return CheckCommandAccess(client, "sm2elo_config", ADMFLAG_CONFIG); }

public Action Cmd_Elo(int client, int args)
{
	if (client) { LoadPublic(); MainMenu(client); return Plugin_Handled; }
	ArrayList order = Order(true); P p; char l[80];
	PrintToServer("[ELO] %d rated players, firstpickgap=%.1f%% swapgap=%d", order.Length, gPickGap, gSwapGap);
	for (int i = 0; i < order.Length && i < 10; i++) { gPlayers.GetArray(order.Get(i), p); Label(p, l, sizeof(l)); PrintToServer("[ELO] %d. %s %.1f (%d-%d) pts=%d", i + 1, l, p.rating, p.wins, p.losses, p.points); }
	delete order;
	return Plugin_Handled;
}

public Action Cmd_Config(int client, int args)
{
	char k[16], v[16], q[128];
	GetCmdArg(1, k, sizeof(k)); GetCmdArg(2, v, sizeof(v)); ReplaceString(v, sizeof(v), ",", ".");
	float f = StringToFloat(v); int n = StringToInt(v);
	bool number = v[0] >= '0' && v[0] <= '9';
	if (args >= 2)
	{
		if (StrEqual(k, "firstpickgap", false) && number && f <= 100.0) gPickGap = f;
		else if (StrEqual(k, "swapgap", false) && n >= 1 && n <= 99) gSwapGap = n;
		else { ReplyToCommand(client, "[ELO] Usage: sm2elo_config firstpickgap <0-100> | swapgap <1-99>"); return Plugin_Handled; }
		gDb.Format(q, sizeof(q), "INSERT OR REPLACE INTO elo_settings VALUES ('firstpickgap', %f)", gPickGap); gDb.Query(Done, q);
		gDb.Format(q, sizeof(q), "INSERT OR REPLACE INTO elo_settings VALUES ('swapgap', %d)", gSwapGap); gDb.Query(Done, q);
	}
	ReplyToCommand(client, "[ELO] firstpickgap=%.1f%% swapgap=%d", gPickGap, gSwapGap);
	return Plugin_Handled;
}

void LoadPublic()
{
	if (SQL_CheckConfig("storage-local")) Database.Connect(PubConnected, "storage-local");
}
public void PubConnected(Database db, const char[] error, any data)
{
	if (db == null) { LogError("SoMoE statistics: %s", error); return; }
	db.Query(PubLoaded, "SELECT s.steamid, p.name, s.points, s.goals, s.assists, s.saves, s.passes, s.interceptions, s.hits, s.own_goals FROM soccer_mod_public_stats s LEFT JOIN soccer_mod_players p ON p.steamid = s.steamid WHERE s.hits > 0 AND s.steamid LIKE 'STEAM_%' ORDER BY s.points DESC LIMIT 500");
	delete db;
}
public void PubLoaded(Database db, DBResultSet r, const char[] error, any data)
{
	if (r == null) { LogError("SoMoE statistics: %s", error); return; }
	gPublic.Clear();
	while (r.FetchRow())
	{
		P p; r.FetchString(0, p.id, sizeof(p.id)); r.FetchString(1, p.name, sizeof(p.name)); p.points = r.FetchInt(2);
		for (int k = 1; k < 8; k++) p.s[k] = r.FetchInt(2 + k);
		p.s[ST_GAMES] = 1;
		int i = Find(gPlayers, p.id);
		if (i != -1) { P e; gPlayers.GetArray(i, e); p.nick = e.nick; }
		gPublic.PushArray(p);
	}
}

ArrayList Order(bool ranked)
{
	ArrayList out = new ArrayList(); ArrayList src = ranked ? gPlayers : gPublic; P p, q;
	for (int i = 0; i < src.Length; i++)
	{
		src.GetArray(i, p);
		if (!ranked) { out.Push(i); continue; }
		if (p.games == 0) continue;
		int at = 0;
		for (; at < out.Length; at++) { src.GetArray(out.Get(at), q); if (p.rating > q.rating) break; }
		if (at == out.Length) out.Push(i); else { out.ShiftUp(at); out.Set(at, i); }
	}
	return out;
}

void MainMenu(int client)
{
	Menu m = new Menu(MainH);
	m.SetTitle("Soccer Mod - ELO Ranking");
	m.AddItem("r", "Ranked leaderboard (5v5/6v6)"); m.AddItem("u", "Unranked leaderboard (all-time points)"); m.AddItem("c", "My card");
	if (Admin(client)) { m.AddItem("n", "Admin: rename a player's stat name"); m.AddItem("a", "Admin: adjust a player's ELO"); }
	m.Display(client, MENU_TIME_FOREVER);
}
public int MainH(Menu m, MenuAction a, int client, int choice)
{
	if (a == MenuAction_End) delete m;
	else if (a == MenuAction_Select)
	{
		char k[4]; m.GetItem(choice, k, sizeof(k));
		switch (k[0])
		{
			case 'r': List(client, true);
			case 'u': List(client, false);
			case 'c': if (Id(client, gView[client], 32)) { gViewRanked[client] = true; gFrom[client] = 0; Card(client); }
			case 'n': Picker(client, true);
			case 'a': Picker(client, false);
		}
	}
	return 0;
}

void List(int client, bool ranked)
{
	Menu m = new Menu(ListH); ArrayList order = Order(ranked), src = ranked ? gPlayers : gPublic; P p; char l[80], line[128];
	gViewRanked[client] = ranked;
	m.SetTitle(ranked ? "ELO - Ranked leaderboard" : "ELO - Unranked leaderboard"); m.ExitBackButton = true;
	if (!order.Length) m.AddItem("", ranked ? "No rated players yet" : "No stats yet", ITEMDRAW_DISABLED);
	for (int i = 0; i < order.Length && i < 100; i++)
	{
		src.GetArray(order.Get(i), p); Label(p, l, sizeof(l));
		if (ranked) Format(line, sizeof(line), "#%d %s - %.0f (%d-%d)", i + 1, l, p.rating, p.wins, p.losses); else Format(line, sizeof(line), "#%d %s - %d pts", i + 1, l, p.points);
		m.AddItem(p.id, line);
	}
	delete order;
	m.Display(client, MENU_TIME_FOREVER);
}
public int ListH(Menu m, MenuAction a, int client, int choice)
{
	if (a == MenuAction_End) delete m;
	else if (a == MenuAction_Cancel && choice == MenuCancel_ExitBack) MainMenu(client);
	else if (a == MenuAction_Select) { m.GetItem(choice, gView[client], 32); gFrom[client] = 1; Card(client); }
	return 0;
}

void CardValues(P p, float v[4])
{
	float g = float(p.s[ST_GAMES] > 0 ? p.s[ST_GAMES] : 1);
	v[0] = p.s[ST_GOALS] / g; v[1] = (p.s[ST_ASSISTS] * 3.0 + p.s[ST_PASSES]) / g;
	v[2] = (p.s[ST_SAVES] * 5.0 + p.s[ST_INTER]) / g; v[3] = p.s[ST_HITS] / g;
}

void Card(int client)
{
	bool ranked = gViewRanked[client]; ArrayList src = ranked ? gPlayers : gPublic, order = Order(ranked);
	P p, o; int at = Find(src, gView[client]), rank = at == -1 ? 0 : order.FindValue(at) + 1; char l[80], line[160];
	if (at != -1) src.GetArray(at, p);
	else { int k = Find(gPlayers, gView[client]); if (k != -1) { gPlayers.GetArray(k, p); p.points = 0; p.games = 0; for (int s = 0; s < 8; s++) p.s[s] = 0; } p.rating = ELO_START; }
	Label(p, l, sizeof(l));
	Menu m = new Menu(CardH);
	m.SetTitle("%s (%s) [%s]", l, ranked ? "Ranked" : "Unranked", rank < 1 ? "BRONZE" : rank <= 3 ? "LEGEND" : rank <= 10 ? "WORLD CLASS" : rank <= 20 ? "GOLD" : rank <= 40 ? "SILVER" : "BRONZE");
	if (rank > 0)
	{
		float my[4], v[4]; int below[4], total, at4[4], sum;
		CardValues(p, my);
		for (int i = 0; i < order.Length; i++)
		{
			if (order.Get(i) == at) continue;
			src.GetArray(order.Get(i), o); CardValues(o, v); total++;
			for (int k = 0; k < 4; k++) if (v[k] < my[k]) below[k]++;
		}
		for (int k = 0; k < 4; k++) { at4[k] = Elo_Attribute(below[k], total); sum += at4[k]; }
		int wr = ranked && p.games > 0 ? 40 + RoundToNearest(59.0 * p.wins / p.games) : 50;
		Format(line, sizeof(line), "OVR %d | SHO %d PAS %d DEF %d TCH %d WR %d", RoundToNearest((sum + wr) / 5.0), at4[0], at4[1], at4[2], at4[3], wr);
	}
	else line = "(no career data yet)";
	m.AddItem("", line, ITEMDRAW_DISABLED);
	char place[8]; if (rank > 0) Format(place, sizeof(place), "#%d", rank); else place = "-";
	if (ranked) Format(line, sizeof(line), "ELO %.0f | rank %s | %dW-%dL | %.1f pts/game", p.rating, place, p.wins, p.losses, p.games > 0 ? float(p.points) / p.games : 0.0);
	else Format(line, sizeof(line), "%d pts | rank %s", p.points, place);
	m.AddItem("", line, ITEMDRAW_DISABLED);
	Format(line, sizeof(line), "G %d A %d OG %d Sv %d Pass %d Int %d Hits %d", p.s[ST_GOALS], p.s[ST_ASSISTS], p.s[ST_OWN], p.s[ST_SAVES], p.s[ST_PASSES], p.s[ST_INTER], p.s[ST_HITS]);
	m.AddItem("", line, ITEMDRAW_DISABLED);
	m.AddItem("x", ranked ? "Unranked card" : "Ranked card"); m.AddItem("j", "Join-name history"); m.AddItem("h", "Admin rename history");
	m.ExitBackButton = true; m.Display(client, MENU_TIME_FOREVER);
	delete order;
}
public int CardH(Menu m, MenuAction a, int client, int choice)
{
	if (a == MenuAction_End) delete m;
	else if (a == MenuAction_Cancel && choice == MenuCancel_ExitBack) { if (gFrom[client]) List(client, gViewRanked[client]); else MainMenu(client); }
	else if (a == MenuAction_Select)
	{
		char k[4], q[256]; m.GetItem(choice, k, sizeof(k));
		if (k[0] == 'x') { gViewRanked[client] = !gViewRanked[client]; Card(client); return 0; }
		gDb.Format(q, sizeof(q), "SELECT name, date(first, 'unixepoch'), date(last, 'unixepoch'), changed_by, admin FROM elo_names WHERE id = '%s' AND admin = %d ORDER BY last DESC LIMIT 20", gView[client], k[0] == 'h');
		gDb.Query(NamesLoaded, q, GetClientUserId(client));
	}
	return 0;
}
public void NamesLoaded(Database db, DBResultSet r, const char[] error, any user)
{
	int client = GetClientOfUserId(user);
	if (!client || r == null) return;
	Menu m = new Menu(NamesH); char n[64], f[16], t[16], by[64], line[192];
	m.SetTitle("Name history"); m.ExitBackButton = true;
	if (r.RowCount == 0) m.AddItem("", "Nothing recorded yet", ITEMDRAW_DISABLED);
	while (r.FetchRow())
	{
		r.FetchString(0, n, sizeof(n)); r.FetchString(1, f, sizeof(f)); r.FetchString(2, t, sizeof(t)); r.FetchString(3, by, sizeof(by));
		if (r.FetchInt(4)) Format(line, sizeof(line), "%s - %s by %s", n, f, by); else Format(line, sizeof(line), "%s - %s to %s", n, f, t);
		m.AddItem("", line, ITEMDRAW_DISABLED);
	}
	m.Display(client, MENU_TIME_FOREVER);
}
public int NamesH(Menu m, MenuAction a, int client, int choice)
{
	if (a == MenuAction_End) delete m; else if (a == MenuAction_Cancel && choice == MenuCancel_ExitBack) Card(client);
	return 0;
}

void Picker(int client, bool rename)
{
	if (!Admin(client)) return;
	Menu m = new Menu(rename ? RenameH : AdjustPickH); P p; char l[80], line[128];
	m.SetTitle(rename ? "ELO - Admin - Rename" : "ELO - Admin - Adjust ELO"); m.ExitBackButton = true;
	for (int online = 1; online >= 0; online--) for (int i = gPlayers.Length - 1; i >= 0; i--)
	{
		gPlayers.GetArray(i, p);
		if ((Client(p.id) != 0) != (online == 1) || m.ItemCount >= 100) continue;
		Label(p, l, sizeof(l)); Format(line, sizeof(line), "%s (%.0f)%s", l, p.rating, online ? "" : " [offline]"); m.AddItem(p.id, line);
	}
	m.Display(client, MENU_TIME_FOREVER);
}
public int RenameH(Menu m, MenuAction a, int client, int choice)
{
	if (a == MenuAction_End) delete m;
	else if (a == MenuAction_Cancel && choice == MenuCancel_ExitBack) MainMenu(client);
	else if (a == MenuAction_Select && Admin(client))
	{
		m.GetItem(choice, gRename[client], 32);
		PrintToChat(client, "%s Type the new stat name in chat (\"-\" clears it, \"cancel\" stops).", TAG);
	}
	return 0;
}
public Action OnClientSayCommand(int client, const char[] command, const char[] text)
{
	if (!client || !gRename[client][0]) return Plugin_Continue;
	char id[32], name[MAX_NAME_LENGTH], by[MAX_NAME_LENGTH], q[384], l[80];
	strcopy(id, sizeof(id), gRename[client]); gRename[client][0] = 0;
	strcopy(name, sizeof(name), text); StripQuotes(name); TrimString(name);
	int i = Find(gPlayers, id);
	if (i == -1 || !name[0] || StrEqual(name, "cancel", false) || !Admin(client)) { PrintToChat(client, "%s Rename stopped.", TAG); return Plugin_Handled; }
	P p; gPlayers.GetArray(i, p);
	if (StrEqual(name, "-")) p.nick[0] = 0; else p.nick = name;
	gPlayers.SetArray(i, p); GetClientName(client, by, sizeof(by));
	gDb.Format(q, sizeof(q), "UPDATE elo_players SET nick = '%s' WHERE id = '%s'", p.nick, id); gDb.Query(Done, q);
	gDb.Format(q, sizeof(q), "INSERT INTO elo_names VALUES ('%s', '%s', 1, %d, %d, '%s')", id, p.nick[0] ? p.nick : "(cleared)", GetTime(), GetTime(), by); gDb.Query(Done, q);
	Label(p, l, sizeof(l)); PrintToChat(client, "%s Stat name is now: %s", TAG, l);
	LogMessage("%L renamed %s", client, id);
	return Plugin_Handled;
}
public int AdjustPickH(Menu m, MenuAction a, int client, int choice)
{
	if (a == MenuAction_End) delete m;
	else if (a == MenuAction_Cancel && choice == MenuCancel_ExitBack) MainMenu(client);
	else if (a == MenuAction_Select) { m.GetItem(choice, gView[client], 32); Adjust(client); }
	return 0;
}
void Adjust(int client)
{
	int i = Find(gPlayers, gView[client]);
	if (i == -1 || !Admin(client)) return;
	P p; gPlayers.GetArray(i, p); char l[80]; Label(p, l, sizeof(l));
	Menu m = new Menu(AdjustH); m.SetTitle("Adjust ELO: %s (%.0f)", l, p.rating); m.ExitBackButton = true;
	static const char step[][] = { "+100", "+50", "+25", "-25", "-50", "-100" };
	for (int k = 0; k < 6; k++) m.AddItem(step[k], step[k]);
	m.Display(client, MENU_TIME_FOREVER);
}
public int AdjustH(Menu m, MenuAction a, int client, int choice)
{
	if (a == MenuAction_End) delete m;
	else if (a == MenuAction_Cancel && choice == MenuCancel_ExitBack) Picker(client, false);
	else if (a == MenuAction_Select && Admin(client))
	{
		char s[8], why[64]; m.GetItem(choice, s, sizeof(s));
		int i = Find(gPlayers, gView[client]);
		if (i == -1) return 0;
		Format(why, sizeof(why), "admin %N", client); LogMessage("%L changed ELO of %s by %s", client, gView[client], s);
		Change(i, Rating(gView[client]) + StringToFloat(s), why); Adjust(client);
	}
	return 0;
}
