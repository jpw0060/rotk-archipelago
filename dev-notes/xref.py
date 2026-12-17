import struct,sys
d=open('SLES_520.17','rb').read(); off,va=0x100,0x110000
W=struct.unpack_from('<%dI'%((0x182800)//4),d,off)
def refs(lo_a,hi_a):
    out=[]
    for i,w in enumerate(W):
        if w>>26!=0x0f: continue
        r=(w>>16)&31; hi=(w&0xffff)<<16
        for j in range(i+1,min(i+9,len(W))):
            x=W[j]
            if x>>26 in (9,0x23,0x2b,0x20,0x24,0x28) and (x>>21)&31==r:
                lo=x&0xffff; lo-=0x10000 if lo&0x8000 else 0
                a=hi+lo
                if lo_a<=a<hi_a: out.append((hex(va+j*4),hex(a),x>>26))
                break
    return out
def cs(a):
    o=a-va+off; return d[o:d.find(b'\0',o)].decode('latin1')
if __name__=='__main__':
    print('upgrade table',refs(0x278600,0x278a00)[:20])
    for a in (0x27c0c0,):
        print('savegame-ptr table',refs(0x28a900,0x28a980)[:10])
    # neighbourhood of the savegame pointer
    for a in range(0x28a920,0x28a980,4):
        v,=struct.unpack_from('<I',d,a-va+off); print(hex(a),hex(v),cs(v) if 0x110000<v<0x2fe000 else '')
