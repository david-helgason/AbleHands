#!/usr/bin/env python3
"""level.py FILE.wav   prints the loudness (dB) of each quarter second of a bounce, one second per
group: enough to see when notes start, how long they ring and how loud they are. No packages."""
import sys, math, os, struct
f=open(os.path.expanduser(sys.argv[1]),'rb').read()
i=f.index(b'fmt '); fmt,ch,sr,_,_,bits=struct.unpack('<HHIIHH',f[i+8:i+24]); j=f.index(b'data'); n=struct.unpack('<I',f[j+4:j+8])[0]; raw=f[j+8:j+8+n]; sw=bits//8
if fmt==3: x=[struct.unpack_from('<f',raw,k)[0] for k in range(0,len(raw)-3,4*ch)]
else: x=[int.from_bytes(raw[k:k+sw],'little',signed=True)/float(1<<(bits-1)) for k in range(0,len(raw)-sw+1,sw*ch)]
print("length",round(len(x)/sr,1),"s; level per quarter second, one second per group")
for t in range(0,int(len(x)/sr*4)):
    print(f"{10*math.log10(sum(v*v for v in x[int(t*sr/4):int((t+1)*sr/4)])/(0.25*sr)+1e-12):4.0f}",end=" " if (t+1)%4 else " | ")
print()
