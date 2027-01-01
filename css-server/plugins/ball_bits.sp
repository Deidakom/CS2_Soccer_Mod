// Testserver only: deterministic ball trials without players, logs raw float bits every tick.
#include <sourcemod>
#include <sdktools>
#include <sdkhooks>
#pragma semicolon 1
#pragma newdecls required
File fi,fo;int row=-1,tick,ticks,ball,startAt,neu;Address seed;bool on;float bp[3],bv[3],ba[3],bw[3];int pt[8],pn;float pf[8][3],po[8][3];Handle hVel;
public void OnPluginStart(){RegServerCmd("bits_run",C_Run);RegServerCmd("bits_stat",C_Stat);}
int Ball(){int e=-1;char n[32];while((e=FindEntityByClassname(e,"func_physbox"))!=-1){GetEntPropString(e,Prop_Data,"m_iName",n,sizeof(n));if(StrEqual(n,"ballon"))return e;}return -1;}
public Action C_Stat(int a){PrintToServer("bits on=%d row=%d tick=%d",on,row,GetGameTickCount());return Plugin_Handled;}
void Tore(){
	int e=-1;char t[32];while((e=FindEntityByClassname(e,"trigger_once"))!=-1){GetEntPropString(e,Prop_Data,"m_iName",t,sizeof(t));if(StrEqual(t,"terro_But")||StrEqual(t,"ct_But"))AcceptEntityInput(e,"Kill");}}
public Action C_Run(int a){ // <in> <out> <start tick> [n round restarts before start, 700 ticks each; -n: n standing bots]
	char n[64],p[PLATFORM_MAX_PATH];GetCmdArg(1,n,sizeof(n));BuildPath(Path_SM,p,sizeof(p),"data/bits_%s.txt",n);fi=OpenFile(p,"r");
	GetCmdArg(2,n,sizeof(n));BuildPath(Path_SM,p,sizeof(p),"logs/bits_%s.csv",n);fo=OpenFile(p,"w");GetCmdArg(3,n,sizeof(n));startAt=StringToInt(n);
	ball=Ball();if(fi==null||fo==null||ball==-1||GetGameTickCount()>=startAt){PrintToServer("bits: geht nicht %d %d",ball,GetGameTickCount());return Plugin_Handled;}
	Tore();GetCmdArg(4,n,sizeof(n));neu=StringToInt(n);GetCmdArg(5,n,sizeof(n));seed=view_as<Address>(StringToInt(n)); // 5: address of IVP_RAND_SEED, logged every tick

	StartPrepSDKCall(SDKCall_Raw);PrepSDKCall_SetVirtual(50);PrepSDKCall_AddParameter(SDKType_Vector,SDKPass_Pointer);PrepSDKCall_AddParameter(SDKType_Vector,SDKPass_Pointer);hVel=EndPrepSDKCall();
	CreateFakeClient("wach"); // unassigned, never spawns; keeps the server from hibernating
	row=-1;tick=ticks=0;on=true;PrintToServer("bits wartet bis %d, jetzt %d",startAt,GetGameTickCount());return Plugin_Handled;}
bool Next(){
	char l[600],w[64][20];int n;
	do{if(!fi.ReadLine(l,sizeof(l))){delete fi;delete fo;on=false;PrintToServer("bits fertig %d",row+1);return false;}TrimString(l);n=ExplodeString(l," ",w,64,20);}while(n<8);
	row++;ticks=StringToInt(w[1]);pn=0;for(int i=0;i<3;i++){bp[i]=StringToFloat(w[2+i]);bv[i]=StringToFloat(w[5+i]);ba[i]=bw[i]=0.0;}
	for(int i=8;i<n;){
		if(StrEqual(w[i],"A")){for(int k=0;k<3;k++)ba[k]=StringToFloat(w[i+1+k]);i+=4;}
		else if(StrEqual(w[i],"W")){for(int k=0;k<3;k++)bw[k]=StringToFloat(w[i+1+k]);i+=4;}
		else if(StrEqual(w[i],"P")&&pn<8){pt[pn]=StringToInt(w[i+1]);for(int k=0;k<3;k++){pf[pn][k]=StringToFloat(w[i+2+k]);po[pn][k]=StringToFloat(w[i+5+k]);}pn++;i+=8;}
		else i++;
	}
	fo.WriteLine("S %d %s",row,w[0]);return true;}
// movement check counter of the physics environment (ball object +8 -> IVP object +24 -> IVP_Environment +0x12c)
int Count(Address a){Address o=view_as<Address>(LoadFromAddress(a+view_as<Address>(8),NumberType_Int32));Address e=view_as<Address>(LoadFromAddress(o+view_as<Address>(24),NumberType_Int32));return LoadFromAddress(e+view_as<Address>(0x12c),NumberType_Int16);}
public void OnGameFrame(){
	if(!on)return;int now=GetGameTickCount();
	if(neu<0&&now==startAt-1500){ServerCommand("bot_stop 1;bot_join_after_player 0;bot_quota %d",-neu);}
	if(now<startAt){if(neu>0&&now>=startAt-700*neu){neu--;LogMessage("bits neustart, ball %d ref %x",Ball(),EntIndexToEntRef(Ball()));ServerCommand("mp_restartgame 1");}return;}
	if(now==startAt){int b=ball;ball=Ball();Tore();int nb;for(int i=1;i<=MaxClients;i++)if(IsClientInGame(i)&&IsPlayerAlive(i))nb++;LogMessage("bits start, spieler %d, ball %d vorher %d ref %x",nb,ball,b,EntIndexToEntRef(ball));}
	Address a=view_as<Address>(GetEntData(ball,FindDataMapInfo(ball,"m_pPhysicsObject")));
	if(tick>=ticks){if(!Next())return;tick=0;AcceptEntityInput(ball,"Wake");TeleportEntity(ball,bp,ba,bv);SDKCall(hVel,a,bv,bw);}
	float p[3],g[3],z[3];GetEntPropVector(ball,Prop_Data,"m_vecAbsOrigin",p);GetEntPropVector(ball,Prop_Data,"m_angAbsRotation",g);
	if(seed)fo.WriteLine("%d %x %x %x %x %x %x %d %d",tick,p[0],p[1],p[2],g[0],g[1],g[2],LoadFromAddress(seed,NumberType_Int32),Count(a));else fo.WriteLine("%d %x %x %x %x %x %x",tick,p[0],p[1],p[2],g[0],g[1],g[2]);
	for(int i=0;i<pn;i++)if(pt[i]==tick){z[0]=p[0]+po[i][0];z[1]=p[1]+po[i][1];z[2]=p[2]+po[i][2];SDKHooks_TakeDamage(ball,0,0,20.0,DMG_SLASH,-1,pf[i],z);}
	tick++;}
