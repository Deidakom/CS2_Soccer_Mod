# ohnedeko.py <xsl_b1.bsp> <neue map.bsp> <ausgabe.bsp>: Original nur mit den Entity-Arten der neuen Map (Vergleichsmap fuer den Bitvergleich)
import sys,struct; sys.path.insert(0,__file__.rsplit('/',1)[0])
from bsp import *
B,A=Bsp(sys.argv[1]),Bsp(sys.argv[2]); art={e['classname'] for e in A.ents()}
e=''.join(b for b in re.findall(r'\{[^{}]*\}\n?',B.lump(0).decode('latin1')) if re.search(r'"classname" "([^"]*)"',b)[1] in art).encode('latin1')+b'\0'
d=bytearray(B.d); d+=b'\0'*(-len(d)%4); struct.pack_into('<4i',d,8,len(d),len(e),B.hdr(0)[2],0); open(sys.argv[3],'wb').write(d+e)
