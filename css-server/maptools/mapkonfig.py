# mapkonfig.py <sm_soccermod-ordner> <alte map> <neue map> : SoMoE-Einstellungen je Mapname mitnehmen (alte bleiben)
import sys,re
d,a,n=sys.argv[1:4]
for f in('soccer_mod_mapdefaults.cfg','soccer_mod_GKAreas.cfg'):
    s=open(d+'/'+f).read()
    if '"%s"'%n in s: continue
    b=re.search(r'\t"%s"\n\t\{.*?\n\t\}\n'%re.escape(a),s,re.S).group(0); open(d+'/'+f,'w').write(s.replace(b,b+b.replace('"%s"'%a,'"%s"'%n),1))
f=d+'/soccer_mod_allowed_maps.cfg'; s=open(f).read()
if n not in s.split(): open(f,'w').write(s.replace(a,n+'\n'+a,1))
