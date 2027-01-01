import struct,lzma,re
class Bsp:
    def __init__(s,f):
        s.d=open(f,'rb').read(); s.f=f
    def hdr(s,i): return struct.unpack_from('<4i',s.d,8+16*i)
    def lump(s,i):
        o,l,v,c=s.hdr(i); b=s.d[o:o+l]
        if b[:4]==b'LZMA':
            a,n=struct.unpack_from('<II',b,4); p=b[12]
            b=lzma.LZMADecompressor(lzma.FORMAT_RAW,filters=[{'id':lzma.FILTER_LZMA1,'dict_size':struct.unpack_from('<I',b,13)[0],'lc':p%9,'lp':p//9%5,'pb':p//45}]).decompress(b[17:],a)
        return b
    def ents(s): return [dict(re.findall(r'"([^"]*)" "([^"]*)"',b)) for b in re.findall(r'\{[^{}]*\}',s.lump(0).decode('latin1'))]
    def phys(s):
        ph=s.lump(29);p=0;R={};s.order=[]
        while p+16<=len(ph):
            m,ds,ks,n=struct.unpack_from('<4i',ph,p);p+=16
            if m<0: break
            b=ph[p:p+ds];sol=[];q=0
            for _ in range(n): z,=struct.unpack_from('<i',b,q); sol.append(b[q+4:q+4+z]); q+=4+z
            R[m]=(sol,ph[p+ds:p+ds+ks]);s.order.append(m);p+=ds+ks
        s.tail=ph[p-16:] if m<0 else b''
        return R
def ledges(sol):
    """alle konvexen Teile eines Solids: (Punkte in Einheiten x,y,z ; Dreiecke [(i,j,k,material)])"""
    c=sol[28:]; root,=struct.unpack_from('<i',c,32); out=[];st=[root]
    while st:
        n=st.pop(); r,l=struct.unpack_from('<2i',c,n)
        if r==0:
            a=n+l; po,_,fl,nt=struct.unpack_from('<iiIh',c,a); T=[];I=set()
            for i in range(nt):
                w=struct.unpack_from('<4I',c,a+16+16*i); t=tuple(x&0xffff for x in w[1:]); T.append(t+((w[0]>>24)&127,)); I|=set(t)
            P={i:struct.unpack_from('<3f',c,a+po+16*i) for i in I}
            out.append(({i:(p[0]/.0254,p[2]/.0254,-p[1]/.0254) for i,p in P.items()},T))
        else: st+=[n+28,n+r]
    return out
