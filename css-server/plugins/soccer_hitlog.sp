// Records every knife hit on the ball so it can be replayed exactly elsewhere. Reads only, never changes the game.
// data/hitlog/<date>_<map>.csv : raw float bits, 45 ticks before to 110 ticks after each hit. data/hitlog/hits.csv : one line per hit.
// !bug : the player marks his last hit as wrong.
#include <sourcemod>
#include <sdktools>
#include <sdkhooks>
#pragma semicolon 1
#pragma newdecls required
#define R 192
#define PRE 45
#define POST 110
#define CR 400
#define HQ 16
public Plugin myinfo = {name="Soccer hit log",author="Soccer Mod",description="Records ball hits for replay",version="1.0"};

int ball=-1, lastTick, hits; Handle hGet; char map[64]; float lastTime;
int rt[R], rf[R]; float rms[R]; int rb[R][12];		// tick, player mask, frame time, ball raw
int pl[R][MAXPLAYERS+1][14];
int ct[MAXPLAYERS+1][CR], cb[MAXPLAYERS+1][CR], cm[MAXPLAYERS+1][CR][4], cn[MAXPLAYERS+1];
int hTick[HQ], hWho[HQ], hUser[HQ], hNr[HQ]; float hForce[HQ][3], hPos[HQ][3], hDmg[HQ]; int hq;
int bugNr[MAXPLAYERS+1], bugTick[MAXPLAYERS+1], anyNr;

public void OnPluginStart()
{
	RegConsoleCmd("sm_bug", Cmd_Bug, "Mark your last ball hit as wrong.");
	StartPrepSDKCall(SDKCall_Raw); PrepSDKCall_SetVirtual(52);		// IPhysicsObject::GetVelocity
	PrepSDKCall_AddParameter(SDKType_Vector,SDKPass_Pointer,_,VENCODE_FLAG_COPYBACK); PrepSDKCall_AddParameter(SDKType_Vector,SDKPass_Pointer,_,VENCODE_FLAG_COPYBACK); hGet=EndPrepSDKCall();
	char p[PLATFORM_MAX_PATH]; BuildPath(Path_SM,p,sizeof p,"data/hitlog"); if(!DirExists(p)) CreateDirectory(p,0o750);
	HookEvent("round_start",Ev_Round,EventHookMode_PostNoCopy); FindBall();
}
public void OnMapStart() { hq=0; lastTick=0; for(int i=0;i<R;i++) rt[i]=-1; for(int i=1;i<=MaxClients;i++) { cn[i]=0; bugNr[i]=0; for(int k=0;k<CR;k++) ct[i][k]=-1; } anyNr=0; FindBall(); GetCurrentMap(map,sizeof map); }
public void Ev_Round(Event e,const char[] n,bool d) { FindBall(); }
public void OnClientPutInServer(int c) { bugNr[c]=0; cn[c]=0; for(int k=0;k<CR;k++) ct[c][k]=-1; }
void FindBall()
{
	int e=-1; char n[32]; ball=-1;
	while((e=FindEntityByClassname(e,"func_physbox"))!=-1) { GetEntPropString(e,Prop_Data,"m_iName",n,sizeof n); if(StrEqual(n,"ballon")) { ball=EntIndexToEntRef(e); SDKUnhook(e,SDKHook_OnTakeDamagePost,Hit); SDKHook(e,SDKHook_OnTakeDamagePost,Hit); return; } }
}
public void Hit(int victim,int attacker,int inflictor,float damage,int type,int weapon,const float force[3],const float pos[3])
{
	if(attacker<1||attacker>MaxClients||!IsClientInGame(attacker)||hq>=HQ) return;
	int i=hq++; hTick[i]=GetGameTickCount(); hWho[i]=attacker; hUser[i]=GetClientUserId(attacker); hForce[i]=force; hPos[i]=pos; hDmg[i]=damage;
	hNr[i]=GetTime()%1000000*100+(++hits)%100; bugNr[attacker]=hNr[i]; bugTick[attacker]=hTick[i]; anyNr=hNr[i];
}
public void OnPlayerRunCmdPost(int c,int buttons,int impulse,const float vel[3],const float ang[3],int weapon,int subtype,int cmdnum,int tickcount,int seed,const int mouse[2])
{
	int k=cn[c]++%CR; ct[c][k]=GetGameTickCount(); cb[c][k]=buttons; cm[c][k][0]=view_as<int>(vel[0]); cm[c][k][1]=view_as<int>(vel[1]); cm[c][k][2]=view_as<int>(ang[1]); cm[c][k][3]=view_as<int>(ang[0]);
}
public void OnGameFrame()
{
	int now=GetGameTickCount(); float t=GetEngineTime(), ms=(t-lastTime)*1000.0; lastTime=t;
	if(now==lastTick) return; lastTick=now; int b=EntRefToEntIndex(ball); if(b==INVALID_ENT_REFERENCE) return;
	int r=now%R; rt[r]=now; rms[r]=ms; rf[r]=0; float a[3],v[3],w[3];
	GetEntPropVector(b,Prop_Data,"m_vecAbsOrigin",a); for(int i=0;i<3;i++) rb[r][i]=view_as<int>(a[i]);
	GetEntPropVector(b,Prop_Data,"m_angAbsRotation",a); for(int i=0;i<3;i++) rb[r][3+i]=view_as<int>(a[i]);
	float o[3]; GetEntPropVector(b,Prop_Data,"m_vecAbsOrigin",o);
	int near=0; for(int c=1;c<=MaxClients;c++) if(IsClientInGame(c)&&IsPlayerAlive(c)) {
		GetClientAbsOrigin(c,a); if(FloatAbs(a[0]-o[0])>400.0||FloatAbs(a[1]-o[1])>400.0) continue; near|=1<<(c-1);
		for(int i=0;i<3;i++) pl[r][c][i]=view_as<int>(a[i]); GetEntPropVector(c,Prop_Data,"m_vecVelocity",v); for(int i=0;i<3;i++) pl[r][c][3+i]=view_as<int>(v[i]);
		pl[r][c][6]=GetEntityFlags(c); pl[r][c][7]=view_as<int>(GetEntPropFloat(c,Prop_Data,"m_flLaggedMovementValue")); pl[r][c][8]=view_as<int>(GetEntPropFloat(c,Prop_Send,"m_flStamina"));
		pl[r][c][9]=GetEntPropEnt(c,Prop_Data,"m_hGroundEntity"); pl[r][c][10]=view_as<int>(GetEntPropFloat(c,Prop_Data,"m_flMaxspeed")); pl[r][c][11]=view_as<int>(GetEntPropFloat(c,Prop_Send,"m_flVelocityModifier"));
		GetEntPropVector(c,Prop_Data,"m_vecBaseVelocity",v); pl[r][c][12]=view_as<int>(v[2]); pl[r][c][13]=GetEntProp(c,Prop_Send,"m_bDucking"); }
	rf[r]=near;
	Address p=view_as<Address>(GetEntData(b,FindDataMapInfo(b,"m_pPhysicsObject")));
	if(p!=Address_Null) { SDKCall(hGet,p,v,w); for(int i=0;i<3;i++) { rb[r][6+i]=view_as<int>(v[i]); rb[r][9+i]=view_as<int>(w[i]); } }
	while(hq>0&&now>=hTick[0]+POST) { Write(0); hq--; for(int i=0;i<hq;i++) { hTick[i]=hTick[i+1]; hWho[i]=hWho[i+1]; hUser[i]=hUser[i+1]; hNr[i]=hNr[i+1]; hForce[i]=hForce[i+1]; hPos[i]=hPos[i+1]; hDmg[i]=hDmg[i+1]; } }
}
float F(int t,int i) { return view_as<float>(rb[t%R][i]); }
float Rise(int t) { float x=F(t,6),y=F(t,7); return RadToDeg(ArcTangent2(F(t,8),SquareRoot(x*x+y*y))); }
float Speed(int t) { float x=F(t,6),y=F(t,7),z=F(t,8); return SquareRoot(x*x+y*y+z*z); }
void Write(int q)
{
	char p[PLATFORM_MAX_PATH],d[16],l[512],s[3][16]; int t0=hTick[q], c=hWho[q]; FormatTime(d,sizeof d,"%Y%m%d"); BuildPath(Path_SM,p,sizeof p,"data/hitlog/%s_%s.csv",d,map);
	if(FileSize(p)>300000000) return; File f=OpenFile(p,"a"); if(f==null) return;
	bool here=GetClientOfUserId(hUser[q])==c&&IsClientInGame(c);
	if(here) { GetClientInfo(c,"cl_interp",s[0],16); GetClientInfo(c,"cl_interp_ratio",s[1],16); GetClientInfo(c,"cl_updaterate",s[2],16); }
	float slow=0.0; int late=0; for(int k=t0-PRE;k<t0+20;k++) if(k>0&&rt[k%R]==k) { if(rms[k%R]>slow) slow=rms[k%R]; if(rms[k%R]>25.0) late++; }
	float lat=here&&!IsFakeClient(c)?GetClientAvgLatency(c,NetFlow_Outgoing)*1000.0:0.0;
	f.WriteLine("H %d tick=%d slot=%d dmg=%.1f force=%x,%x,%x pos=%x,%x,%x interp=%s ratio=%s upd=%s ping=%.0f slow=%.1f late=%d",hNr[q],t0,c,hDmg[q],hForce[q][0],hForce[q][1],hForce[q][2],hPos[q][0],hPos[q][1],hPos[q][2],s[0],s[1],s[2],lat,slow,late);
	float top=-9999.0;
	for(int k=t0-PRE;k<t0+POST;k++) { int r=k%R; if(k<0||rt[r]!=k) continue; if(k>t0&&F(k,2)>top) top=F(k,2);
		l[0]=0; for(int i=0;i<12;i++) Format(l,sizeof l,"%s %x",l,rb[r][i]); f.WriteLine("B %d%s %.1f",k-t0,l,rms[r]);
		for(int i=1;i<=MaxClients;i++) if(rf[r]&(1<<(i-1))) { l[0]=0; for(int j=0;j<14;j++) Format(l,sizeof l,"%s %x",l,pl[r][i][j]); f.WriteLine("P %d %d%s",k-t0,i,l); } }
	for(int i=1;i<=MaxClients;i++) for(int j=0;j<CR;j++) { int k=(cn[i]+j)%CR; if(ct[i][k]>=t0-PRE&&ct[i][k]<t0+POST&&rf[ct[i][k]%R]&(1<<(i-1))) f.WriteLine("C %d %d %x %x %x %x %x",ct[i][k]-t0,i,cb[i][k],cm[i][k][0],cm[i][k][1],cm[i][k][2],cm[i][k][3]); }
	delete f;
	BuildPath(Path_SM,p,sizeof p,"data/hitlog/hits.csv"); bool neu=!FileExists(p); f=OpenFile(p,"a"); if(f==null) return;
	if(neu) f.WriteLine("nr,zeit,map,slot,blick,laufmodus,sprint,ball_vorher,hoehe_vorher,punkt_z,tempo1,tempo5,tempo20,steig1,steig5,steig20,max_hoehe,interp,ratio,ping,ticks_verspaetet,max_ms");
	float view=0.0; for(int j=0;j<CR;j++) if(ct[c][j]==t0) view=view_as<float>(cm[c][j][3]); int r=t0%R; float o=F(t0,2); FormatTime(d,sizeof d,"%H:%M:%S");
	int fl=pl[r][c][6]; char m[8]; m=fl&FL_DUCKING?"duck":!(fl&FL_ONGROUND)?"luft":"boden";
	f.WriteLine("%d,%s,%s,%d,%.1f,%s,%.2f,%.0f,%.1f,%.1f,%.0f,%.0f,%.0f,%.1f,%.1f,%.1f,%.1f,%s,%s,%.0f,%d,%.1f",hNr[q],d,map,c,view,m,view_as<float>(pl[r][c][7]),Speed(t0),o,hPos[q][2]-o,Speed(t0+1),Speed(t0+5),Speed(t0+20),Rise(t0+1),Rise(t0+5),Rise(t0+20),top,s[0],s[1],lat,late,slow);
	delete f;
}
public Action Cmd_Bug(int c,int args)
{
	int nr=c?bugNr[c]:anyNr; if(!nr) { ReplyToCommand(c,"[SM] No ball hit recorded yet."); return Plugin_Handled; }
	char p[PLATFORM_MAX_PATH],d[32]; BuildPath(Path_SM,p,sizeof p,"data/hitlog/bugs.csv"); File f=OpenFile(p,"a"); FormatTime(d,sizeof d,"%Y-%m-%d %H:%M:%S");
	int ago=c?GetGameTickCount()-bugTick[c]:0; if(f!=null) { f.WriteLine("%d,%s,%s,%d,%d",nr,d,map,c,ago); delete f; }
	if(c) PrintToChat(c,"\x04[SM]\x01 Hit marked as wrong (%.0f s ago). Thanks!",ago*GetTickInterval()); else PrintToServer("marked %d",nr); return Plugin_Handled;
}
