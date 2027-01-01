// Testserver only: replays soccer_hitlog scenes (SCENE format of css-ball/src/nachspiel.cpp) with a bot, one command per tick.
#include <sourcemod>
#include <sdktools>
#pragma semicolon 1
#pragma newdecls required
#define MT 160
File fi,fo; bool on; int bot,ball,tick,row,n,k0; char nm[48]; float b[12],p[6],stam,mod,sh[3],lag[MT],cv[MT][4]; int cb[MT],duck,rest; Handle hVel,hGet; int wait;
public void OnPluginStart(){RegServerCmd("hr_run",C_Run);RegServerCmd("hr_stat",C_Stat);RegServerCmd("ab_mensch",C_Mensch);}
public Action C_Mensch(int a){char s[32];GetCmdArg(1,s,sizeof(s));Address q=view_as<Address>(StringToInt(s)+0x6612d4);if(LoadFromAddress(q,NumberType_Int16)==0x840f)StoreToAddress(q,0xe990,NumberType_Int16);return Plugin_Handled;}
public Action C_Stat(int a){PrintToServer("hr on=%d row=%d",on,row);return Plugin_Handled;}
Address Phys(){return view_as<Address>(GetEntData(ball,FindDataMapInfo(ball,"m_pPhysicsObject")));}
void Vel(const float v[3],const float w[3]){if(hVel==null){StartPrepSDKCall(SDKCall_Raw);PrepSDKCall_SetVirtual(50);PrepSDKCall_AddParameter(SDKType_Vector,SDKPass_Pointer);PrepSDKCall_AddParameter(SDKType_Vector,SDKPass_Pointer);hVel=EndPrepSDKCall();}SDKCall(hVel,Phys(),v,w);}
public Action C_Run(int a){char s[64],q[PLATFORM_MAX_PATH];GetCmdArg(1,s,sizeof(s));BuildPath(Path_SM,q,sizeof(q),"data/%s.txt",s);fi=OpenFile(q,"r");GetCmdArg(2,s,sizeof(s));BuildPath(Path_SM,q,sizeof(q),"logs/%s.csv",s);fo=OpenFile(q,"w");
	bot=0;for(int i=1;i<=MaxClients;i++)if(IsClientInGame(i)&&IsFakeClient(i)&&IsPlayerAlive(i)&&GetClientTeam(i)>1){bot=i;break;}
	int e=-1;ball=-1;while((e=FindEntityByClassname(e,"func_physbox"))!=-1){GetEntPropString(e,Prop_Data,"m_iName",s,sizeof(s));if(StrEqual(s,"ballon"))ball=e;}
	if(fi==null||fo==null||!bot||ball==-1){PrintToServer("hr: geht nicht %d %d",bot,ball);return Plugin_Handled;}
	e=-1;while((e=FindEntityByClassname(e,"trigger_once"))!=-1){GetEntPropString(e,Prop_Data,"m_iName",s,sizeof(s));if(StrEqual(s,"terro_But")||StrEqual(s,"ct_But"))AcceptEntityInput(e,"Kill");}
	for(int k=0;k<2;k++){int g=GetPlayerWeaponSlot(bot,k);if(g!=-1){RemovePlayerItem(bot,g);AcceptEntityInput(g,"Kill");}}
	FakeClientCommand(bot,"use weapon_knife");if(FindConVar("soccer_ext_sprint")==null)SetEntProp(bot,Prop_Data,"m_takedamage",0);row=-1;tick=n=0;wait=0;on=true;PrintToServer("hr laeuft");return Plugin_Handled;}
bool Next(){static char l[1400],w[40][32];
	do{if(!fi.ReadLine(l,sizeof(l))){delete fi;delete fo;on=false;return false;}}while(StrContains(l,"SCENE")!=0);
	TrimString(l);ExplodeString(l," ",w,40,32);row++;strcopy(nm,sizeof(nm),w[1]);k0=StringToInt(w[2]);n=StringToInt(w[3])-k0;if(n>MT)n=MT;for(int i=0;i<12;i++)b[i]=StringToFloat(w[4+i]);for(int i=0;i<6;i++)p[i]=StringToFloat(w[16+i]);
	duck=StringToInt(w[22]);stam=StringToFloat(w[23]);mod=StringToFloat(w[24]);rest=StringToInt(w[27]);for(int i=0;i<3;i++)sh[i]=StringToFloat(w[30+i]);
	for(int i=0;i<n;i++){fi.ReadLine(l,sizeof(l));TrimString(l);int m=ExplodeString(l," ",w,40,32),q=StringToInt(w[1]);lag[i]=StringToFloat(w[0]);cb[i]=0;for(int k=0;k<4;k++)cv[i][k]=i?cv[i-1][k]:0.0;if(q>0&&m>=2+5*q){int o=2+5*(q-1);for(int c=0;c<q;c++)cb[i]|=StringToInt(w[2+5*c]);for(int k=0;k<4;k++)cv[i][k]=StringToFloat(w[o+1+k]);}else if(i)cb[i]=cb[i-1];}
	return true;}
public void OnGameFrame(){if(!on)return;
	if(tick>=n){if(!Next())return;tick=-3;fo.WriteLine("S %s",nm);float far[3]={-800.0,900.0,16.0},z[3];TeleportEntity(ball,far,z,z);far[0]=300.0;far[1]=1200.0;TeleportEntity(bot,far,z,z);}
	if(tick==0){float o[3],a[3],v[3],w[3],x[3],y[3];for(int i=0;i<3;i++){o[i]=b[i]+sh[i];a[i]=b[3+i];v[i]=b[6+i];w[i]=b[9+i];x[i]=p[i];y[i]=p[3+i];}
		AcceptEntityInput(ball,"Wake");TeleportEntity(ball,o,a,v);Vel(v,w);if(rest)AcceptEntityInput(ball,"Sleep");TeleportEntity(bot,x,NULL_VECTOR,y);SetEntPropFloat(bot,Prop_Send,"m_flStamina",stam);SetEntPropFloat(bot,Prop_Send,"m_flVelocityModifier",mod);
		int g=GetPlayerWeaponSlot(bot,2);if(g!=-1)SetEntPropFloat(g,Prop_Send,"m_flNextPrimaryAttack",0.0);}
	if(tick>=0){SetEntPropFloat(bot,Prop_Data,"m_flLaggedMovementValue",lag[tick]);float o[3],q[3];GetEntPropVector(ball,Prop_Data,"m_vecAbsOrigin",o);GetClientAbsOrigin(bot,q);fo.WriteLine("B %d %.4f %.4f %.4f P %.4f %.4f %.4f",tick+k0,o[0],o[1],o[2],q[0],q[1],q[2]);}
	tick++;}
public Action OnPlayerRunCmd(int c,int &bt,int &imp,float vel[3],float ang[3],int &w){if(!on||c!=bot)return Plugin_Continue;int i=tick-1;bt=0;vel[0]=vel[1]=vel[2]=0.0;if(i>=0&&i<n){bt=cb[i];vel[0]=cv[i][0];vel[1]=cv[i][1];ang[1]=cv[i][2];ang[0]=cv[i][3];ang[2]=0.0;}
	static int va=-1;if(va==-1)va=FindDataMapInfo(c,"v_angle");SetEntDataVector(c,va,ang);return Plugin_Changed;}
