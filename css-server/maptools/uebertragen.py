#!/usr/bin/python3
"""uebertragen.py <xsl_b1.bsp> <ziel.bsp> <neu.bsp>
Bringt den Ball von ka_soccer_xsl_stadium_b1 1:1 in eine andere, fertig kompilierte CS:S-Map.
Den Ball zu kopieren reicht nicht: vbsp berechnet beim Kompilieren die Kollision von Boden, Toren und Banden neu.
Hier kommen deshalb Byte fuer Byte aus dem Original:
  - PHYSCOLLIDE: Ball, komplette Weltkollision (Solid 0 mit Materialtabelle), Ballwaende, Feldlinien
  - Brushes (Ebenen/Seiten, wichtig fuer Messer und Spieler) aller Teile, die in beiden Maps gleich liegen
Voraussetzung: Feld, Tore und Banden liegen in der Zielmap an derselben Stelle wie im Original; das wird geprueft."""
import sys,struct,collections,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bsp import *
X,A=Bsp(sys.argv[1]),Bsp(sys.argv[2]); px,pa=X.phys(),A.phys(); new={m:pa[m] for m in pa}
def models(B):
    M=B.lump(14); r=[(0,'worldspawn','',None)]
    for e in B.ents():
        if e.get('model','').startswith('*'):
            m=int(e['model'][1:]); o=[float(v) for v in e.get('origin','0 0 0').split()]; bb=struct.unpack_from('<6f',M,48*m)
            r.append((m,e['classname'],e.get('targetname',''),tuple(round(bb[i]+o[i%3]) for i in range(6))))
    return r
mx,ma=models(X),models(A)
KL=('func_physbox','func_wall','func_clip_vphysics','func_brush'); pairs=[(0,0)]; n=0
for m,c,t,bb in ma:
    if c not in KL or m not in pa: continue
    s=[x for x in mx if x[1]==c and x[3]==bb and x[0] in px]
    if s: pairs.append((s[0][0],m)); n+=px[s[0][0]]!=pa[m]; new[m]=px[s[0][0]]
    elif c!='func_brush': print('Achtung, nicht im Original:',c,t,bb)
ball=[p for p in pairs if any(m==p[1] and c=='func_physbox' and t=='ballon' for m,c,t,_ in ma)]
if len(ball)!=1: sys.exit('Ball "ballon" liegt nicht wie im Original')
for w in [x for x in mx if x[1]=='func_wall']:
    if not any(p[0]==w[0] for p in pairs): sys.exit('Ballwand fehlt in der Zielmap: %s'%(w[3],))
# --- Brushes
def brushes(B):
    nodes,lv,lb,br,M=B.lump(5),B.lump(10),B.lump(17),B.lump(18),B.lump(14); R={}
    for m in range(len(M)//48):
        st=[struct.unpack_from('<9f3i',M,48*m)[9]]; S=set()
        while st:
            x=st.pop()
            if x>=0: st+=struct.unpack_from('<2i',nodes,32*x+4)
            else: fb,nb=struct.unpack_from('<2H',lv,32*(-1-x)+24); S|=set(struct.unpack_from('<%dH'%nb,lb,2*fb))
        R[m]=S
    return R
def box(B,i):
    f,k,c=struct.unpack_from('<3i',B.br,12*i); lo=[None]*3; hi=[None]*3
    for j in range(k):
        p=struct.unpack_from('<4f',B.pl,20*struct.unpack_from('<H',B.bs,8*(f+j))[0])
        for a in range(3):
            if p[a]>.99999: hi[a]=p[3] if hi[a] is None else min(hi[a],p[3])
            if p[a]<-.99999: lo[a]=-p[3] if lo[a] is None else max(lo[a],-p[3])
    return tuple(None if v is None else round(v*2) for v in lo+hi),c
def tex(B,i):
    if i<0: return ''
    t=struct.unpack_from('<16f2i',B.lump6,72*i); q=struct.unpack_from('<3f5i',B.lump2,32*t[17]); o=struct.unpack_from('<i',B.lump44,4*q[3])[0]; return B.lump43[o:B.lump43.index(b'\0',o)].decode().upper()
for B in(X,A): B.br,B.bs,B.pl,B.lump6,B.lump2,B.lump43,B.lump44=(B.lump(i) for i in(18,19,1,6,2,43,44)); B.mb=brushes(B)
br,bs,pl=bytearray(A.br),bytearray(A.bs),bytearray(A.pl); pmap={}; bmap={}; done=0
for sx,sa in pairs:
    cand=collections.defaultdict(list)
    for i in A.mb[sa]: cand[box(A,i)].append(i)
    for i in sorted(X.mb[sx]):
        k=box(X,i); c=cand.get(k,[])
        if len(c)!=1 or None in k[0]: continue
        bmap[(sx,i)]=c[0]; f,cnt,ct=struct.unpack_from('<3i',X.br,12*i); fa,ca,_=struct.unpack_from('<3i',A.br,12*c[0])
        T=[struct.unpack_from('<Hhhh',A.bs,8*(fa+j)) for j in range(ca)]; byname={}
        for t in T: byname.setdefault(tex(A,t[1]),t[1])
        ebenen=[(struct.unpack_from('<4f',A.pl,20*t[0]),t[1]) for t in T]; first=len(bs)//8
        for j in range(cnt):
            p,ti,di,bv=struct.unpack_from('<Hhhh',X.bs,8*(f+j)); e=p&~1
            if e not in pmap: pmap[e]=len(pl)//20; pl+=X.pl[20*e:20*e+40]
            q=struct.unpack_from('<4f',X.pl,20*p); t=byname.get(tex(X,ti))
            if t is None: t=min(ebenen,key=lambda z:sum((u-v)**2 for u,v in zip(z[0][:3],q[:3])))[1] # gleiche Seite der Zielmap
            bs+=struct.pack('<Hhhh',pmap[e]+(p&1),t,di,bv)
        struct.pack_into('<3i',br,12*c[0],first,cnt,ct); done+=1
if len(pl)//20>65535 or len(bs)//8>65535: sys.exit('Zu viele Ebenen/Seiten')
print('Brushes aus dem Original:',done)
# --- Brushnummern in den Kollisionsdaten: auf vorhandene der Zielmap umschreiben (falsche Nummern lassen das Spiel abstuerzen)
boden=[i for i in A.mb[0] if box(A,i)==((-2560,-3328,-64,2560,3328,0),1)]
if len(boden)!=1: sys.exit('Spielfeldboden nicht wie im Original gefunden')
def nummern(sol,sx,ersatz):
    b=bytearray(sol); c=28; root,=struct.unpack_from('<i',b,c+32); st=[root]; fremd=0
    while st:
        k=st.pop(); r,l=struct.unpack_from('<2i',b,c+k)
        if r: st+=[k+28,k+r]
        if l:
            a=c+k+l; fl,=struct.unpack_from('<i',b,a+8)
            if fl&3: continue # Huelle mehrerer Teile: das Feld ist ein Verweis, keine Nummer
            g,=struct.unpack_from('<i',b,a+4); z=bmap.get((sx,g))
            if z is None: z=ersatz; fremd+=1
            struct.pack_into('<i',b,a+4,z)
    return bytes(b),fremd
for sx,sa in pairs:
    sol,kv=new[sa]; ers=boden[0] if sa==0 else min(A.mb[sa])
    if sa==0:
        t=px[0][1].decode('latin1'); kv=(re.search(r'staticsolid \{.*?\}\n',t,re.S).group(0)+t[t.index('materialtable'):]).encode('latin1'); sol=[px[0][0][0]] # ohne Wasser des Originals
        print('Weltkollision: Teile',len(ledges(pa[0][0][0])),'->',len(ledges(sol[0])))
    r=[nummern(s,sx,ers) for s in sol]; new[sa]=([q[0] for q in r],kv)
    if sa==0: print('  davon ausserhalb des Feldes (nur fuer die Physik da):',sum(q[1] for q in r))
print('Ball, Waende, Linien uebernommen:',len(pairs)-1,'davon vorher anders:',n)
out=b''
for m in A.order:
    sol,kv=new[m]; blob=b''.join(struct.pack('<i',len(s))+s for s in sol); out+=struct.pack('<4i',m,len(blob),len(kv),len(sol))+blob+kv
neu={29:out+A.tail,18:bytes(br),19:bytes(bs),1:bytes(pl)}
d=bytearray(A.d)
for i,b in neu.items(): d+=b'\0'*(-len(d)%4); struct.pack_into('<4i',d,8+16*i,len(d),len(b),A.hdr(i)[2],0); d+=b
open(sys.argv[3],'wb').write(d); N=Bsp(sys.argv[3]); nb=len(N.lump(18))//12
assert all(N.lump(i)==A.lump(i) for i in range(64) if i not in neu)
print('ok:',sys.argv[3],len(d),'Bytes')
