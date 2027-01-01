// Testserver only: replays old lab scenarios (B/M format) and recorded knife hits with a bot.
#include <sourcemod>
#include <sdktools>
#include <sdkhooks>
#pragma semicolon 1
#pragma newdecls required
#define MAXM 48
File fi, fo; Address seed; int startAt, row=-1, tick, ticks, bot, ball; bool on;
int nTel; char nm[48]; float bp[3],bv[3],ba[3],pp[3],pa[2]; int bt,extra; int mt[MAXM],mb[MAXM],mn; float mf[MAXM],ms[MAXM],my[MAXM],mx[MAXM];
Handle hVel; int son,soff,xon,xoff; float bw[3],vp[3],vv[3]; bool vset;
public void OnPluginStart(){RegServerCmd("ab_run",C_Run);RegServerCmd("ab_stat",C_Stat);RegServerCmd("ab_mensch",C_Mensch);}
// test only: CheckJumpButton makes bots crouch when they jump; skip that branch so a bot jumps like a human. Arg: address of server_srv.so
public Action C_Mensch(int a){char n[32];GetCmdArg(1,n,sizeof(n));Address p=view_as<Address>(StringToInt(n)+0x6612d4);int w=LoadFromAddress(p,NumberType_Int16);if(w==0x840f)StoreToAddress(p,0xe990,NumberType_Int16);PrintToServer("ab mensch %x -> %x",w,LoadFromAddress(p,NumberType_Int16)&0xffff);return Plugin_Handled;}
int Ball(){int e=-1;char n[32];while((e=FindEntityByClassname(e,"func_physbox"))!=-1){GetEntPropString(e,Prop_Data,"m_iName",n,sizeof(n));if(StrEqual(n,"ballon"))return e;}return -1;}
void PhysVel(int b,const float v[3]){
	if(hVel==null){StartPrepSDKCall(SDKCall_Raw);PrepSDKCall_SetVirtual(50);PrepSDKCall_AddParameter(SDKType_Vector,SDKPass_Pointer);PrepSDKCall_AddParameter(SDKType_Vector,SDKPass_Pointer);hVel=EndPrepSDKCall();}
	Address a=view_as<Address>(GetEntData(b,FindDataMapInfo(b,"m_pPhysicsObject")));if(a!=Address_Null)SDKCall(hVel,a,v,bw);}
public Action C_Stat(int a){PrintToServer("ab on=%d row=%d bot=%d blick=%d",on,row,bot,nTel);return Plugin_Handled;}
bool Setup(){
	bot=0;for(int i=1;i<=MaxClients;i++)if(IsClientInGame(i)&&IsFakeClient(i)&&IsPlayerAlive(i)&&GetClientTeam(i)>1){bot=i;break;}
	ball=Ball();if(fi==null||fo==null||!bot||ball==-1){PrintToServer("ab: geht nicht %d %d",bot,ball);return false;}
	SDKHook(ball,SDKHook_OnTakeDamage,OnDmg);
	int e=-1;char t[32];while((e=FindEntityByClassname(e,"trigger_once"))!=-1){GetEntPropString(e,Prop_Data,"m_iName",t,sizeof(t));if(StrEqual(t,"terro_But")||StrEqual(t,"ct_But"))AcceptEntityInput(e,"Kill");}
	for(int s=0;s<2;s++){int g=GetPlayerWeaponSlot(bot,s);if(g!=-1){RemovePlayerItem(bot,g);AcceptEntityInput(g,"Kill");}}
	FakeClientCommand(bot,"use weapon_knife");if(FindConVar("soccer_ext_sprint")==null)SetEntProp(bot,Prop_Data,"m_takedamage",0); // plain server: god mode like SoMoE
	fo.WriteLine("H bot speed=%.2f lag=%.2f pushscale=%d",GetEntPropFloat(bot,Prop_Data,"m_flMaxspeed"),GetEntPropFloat(bot,Prop_Data,"m_flLaggedMovementValue"),FindConVar("phys_pushscale").IntValue);
	return true;}
public Action C_Run(int a){
	char n[64],p[PLATFORM_MAX_PATH];GetCmdArg(1,n,sizeof(n));BuildPath(Path_SM,p,sizeof(p),"data/ab_%s.txt",n);fi=OpenFile(p,"r");
	GetCmdArg(2,n,sizeof(n));BuildPath(Path_SM,p,sizeof(p),"logs/ab_%s.csv",n);fo=OpenFile(p,"w");
	GetCmdArg(4,n,sizeof(n));seed=view_as<Address>(StringToInt(n)); // address of IVP_RAND_SEED
	extra=0;if(a>4){GetCmdArg(5,n,sizeof(n));extra=StringToInt(n);} // more standing bots
	startAt=0;if(a>2){GetCmdArg(3,n,sizeof(n));startAt=StringToInt(n);if(GetGameTickCount()>=startAt){PrintToServer("ab: zu spaet %d",GetGameTickCount());return Plugin_Handled;}} // fixed start tick
	if(startAt)CreateFakeClient("wach");else if(!Setup())return Plugin_Handled; // fixed start: bot joins 1000 ticks earlier
	row=-1;tick=ticks=0;on=true;PrintToServer("ab laeuft bot %d ball %d",bot,ball);return Plugin_Handled;}
public Action OnDmg(int v,int &at,int &inf,float &d,int &ty,int &w,float f[3],float p[3]){
	if(on)fo.WriteLine("k %d %d %d %.2f %.2f %.2f %.2f %.3f %.3f %.3f",row,tick,at,d,f[0],f[1],f[2],p[0],p[1],p[2]);return Plugin_Continue;}
bool Next(){
	static char l[4000],w[400][16];int n;
	do{if(!fi.ReadLine(l,sizeof(l))){delete fi;delete fo;on=false;PrintToServer("ab fertig %d",row+1);return false;}TrimString(l);n=ExplodeString(l," ",w,400,16);row++;}while(n<8);
	strcopy(nm,sizeof(nm),w[0]);ticks=StringToInt(w[1]);bt=0;mn=0;son=soff=xon=xoff=0;vset=false;
	for(int i=0;i<3;i++){bp[i]=StringToFloat(w[2+i]);bv[i]=StringToFloat(w[5+i]);ba[i]=bw[i]=0.0;}
	for(int i=8;i<n;){
		if(StrEqual(w[i],"A")){for(int k=0;k<3;k++)ba[k]=StringToFloat(w[i+1+k]);i+=4;}
		else if(StrEqual(w[i],"B")){for(int k=0;k<3;k++)pp[k]=StringToFloat(w[i+1+k]);pa[0]=StringToFloat(w[i+4]);pa[1]=StringToFloat(w[i+5]);i+=6;}
		else if(StrEqual(w[i],"M")&&mn<MAXM){mt[mn]=StringToInt(w[i+1]);mb[mn]=StringToInt(w[i+2]);mf[mn]=StringToFloat(w[i+3]);ms[mn]=StringToFloat(w[i+4]);my[mn]=StringToFloat(w[i+5]);mx[mn]=StringToFloat(w[i+6]);mn++;i+=7;}
		else if(StrEqual(w[i],"L")){son=StringToInt(w[i+1]);soff=StringToInt(w[i+2]);i+=3;} // sprint ticks
		else if(StrEqual(w[i],"W")){for(int k=0;k<3;k++)bw[k]=StringToFloat(w[i+1+k]);i+=4;} // ball spin, local axes
		else if(StrEqual(w[i],"V")){vset=true;for(int k=0;k<3;k++){vp[k]=StringToFloat(w[i+1+k]);vv[k]=StringToFloat(w[i+4+k]);}i+=7;} // player place and speed when the ball appears
		else if(StrEqual(w[i],"X")){xon=StringToInt(w[i+1]);xoff=StringToInt(w[i+2]);i+=3;} // sprint factor 1.25 set directly
		else if(StrEqual(w[i],"T")){bt=StringToInt(w[i+1]);i+=2;} // ball appears at this tick
		else i++;
	}
	return true;}
void Place(){AcceptEntityInput(ball,"Wake");TeleportEntity(ball,bp,ba,bv);PhysVel(ball,bv);}
public void OnGameFrame(){
	if(!on)return;int now=GetGameTickCount();if(startAt&&now==startAt-1000)ServerCommand(extra?"bot_stop 1;bot_quota %d":"bot_quota %d",1+extra);if(now<startAt)return;
	if(now==startAt&&!Setup()){on=false;return;}
	if(tick>=ticks){
		float z[3],g[3];if(!Next())return;tick=0;
		if(seed){ // random state and movement check counter of the physics at the start of this scene
			int o=LoadFromAddress(view_as<Address>(GetEntData(ball,FindDataMapInfo(ball,"m_pPhysicsObject"))+8),NumberType_Int32),v=LoadFromAddress(view_as<Address>(o+24),NumberType_Int32);
			fo.WriteLine("S %d %s ticks=%d seed=%d count=%d",row,nm,ticks,LoadFromAddress(seed,NumberType_Int32),LoadFromAddress(view_as<Address>(v+0x12c),NumberType_Int16));}
		else fo.WriteLine("S %d %s ticks=%d",row,nm,ticks);
		g[0]=pa[1];g[1]=pa[0];TeleportEntity(bot,pp,g,z);SetEntPropFloat(bot,Prop_Send,"m_flStamina",0.0);
		if(bt==0)Place();else{float far[3]={-800.0,900.0,16.0};TeleportEntity(ball,far,ba,z);PhysVel(ball,z);}
	}
	if(!xon&&FindConVar("soccer_ext_sprint")==null)SetEntPropFloat(bot,Prop_Data,"m_flLaggedMovementValue",son>0&&tick>son&&tick<=soff?1.25:1.0); // plain server: same speed-up without plugin
	float p[3],a[3],v[3],q[3];GetEntPropVector(ball,Prop_Data,"m_vecAbsOrigin",p);GetEntPropVector(ball,Prop_Data,"m_angAbsRotation",a);
	GetClientAbsOrigin(bot,q);GetEntPropVector(bot,Prop_Data,"m_vecVelocity",v);
	fo.WriteLine("B %d %d %.6f %.6f %.6f %.4f %.4f %.4f",row,tick,p[0],p[1],p[2],a[0],a[1],a[2]);
	fo.WriteLine("q %d %d %.3f %.3f %.3f %.3f %.3f %.3f %.3f",row,tick,q[0],q[1],q[2],v[0],v[1],v[2],GetEntPropFloat(bot,Prop_Data,"m_flLaggedMovementValue"));
	if(bt>0&&tick==bt){Place();if(vset)TeleportEntity(bot,vp,NULL_VECTOR,vv);}
	if(xon&&(tick==xon||tick==xoff))SetEntPropFloat(bot,Prop_Data,"m_flLaggedMovementValue",tick==xon?1.25:1.0);
	if(tick==0&&!IsPlayerAlive(bot))fo.WriteLine("X bot tot");
	tick++;}
public Action OnPlayerRunCmd(int c,int &b,int &imp,float vel[3],float ang[3],int &w){
	if(!on||c!=bot||row<0)return Plugin_Continue;
	b=0;vel[0]=vel[1]=vel[2]=0.0;ang[0]=pa[1];ang[1]=pa[0];ang[2]=0.0;
	for(int i=0;i<mn;i++)if(tick-1>=mt[i]){b=mb[i];vel[0]=mf[i];vel[1]=ms[i];ang[1]=my[i];ang[0]=mx[i];}
	// bots trace along their own eye angles. Not by TeleportEntity: that rechecks the collisions of the physics shadow and drops its floor contact, which never happens to a human
	static int va=-1;if(va==-1){va=FindDataMapInfo(c,"v_angle");PrintToServer("ab v_angle %d",va);}
	if(va>0)SetEntDataVector(c,va,ang);else TeleportEntity(c,NULL_VECTOR,ang,NULL_VECTOR);
	return Plugin_Changed;}
