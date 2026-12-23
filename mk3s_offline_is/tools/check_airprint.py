import struct,sys,binascii,math
import os
for n in ('M3_1X','M3_2SQ','M3_3SH','M3_5FN','M3_4FL'):
    if not os.path.exists(f'{sys.argv[1]}/{n}.ist'):
        print(n,'MISSING');continue
    d=open(f'{sys.argv[1]}/{n}.ist','rb').read()
    H=d[:512];assert binascii.crc_hqx(H[:510]+b'\0\0',0xffff)==struct.unpack('<H',H[510:])[0]
    st=struct.unpack('<4i',H[72:88]);en=struct.unpack('<4i',H[88:104]);N,TS=struct.unpack('<II',H[104:112])
    sh=H[43-1],H[43];p=list(st);tr=[];ev=[];safe=[];t=0;emax=0
    for b in range(N):
        B=d[512*(b+1):512*(b+2)];assert binascii.crc_hqx(B[:6]+b'\0\0'+B[8:],0xffff)==struct.unpack('<H',B[6:8])[0]
        assert struct.unpack('<I',B[2:6])[0]==b and list(struct.unpack('<3i',B[12:24]))==p[:3],b
        fl=struct.unpack('<H',B[8:10])[0]
        for r in range(B[10]):
            q=B[24+4*r:28+4*r]
            if q[3]==0x80: ev.append((round(t/1000,2),q[0],q[1]|q[2]<<8));continue
            x,y,e,z=struct.unpack('4b',q);p[0]+=x;p[1]+=y;p[2]+=z;p[3]+=e;emax=max(emax,abs(e));tr.append(tuple(p));t+=1
        if fl&1:safe.append(t/1000)
    assert p==list(en) and t==TS and len(d)==512*(N+1)
    X=[a[0]/100 for a in tr];Y=[a[1]/100 for a in tr];Z=[a[2]/400 for a in tr]
    w=20;v=[math.hypot(X[i+w]-X[i],Y[i+w]-Y[i])/(w/1000) for i in range(len(X)-w)]
    ax=max(abs(X[i+40]-2*X[i+20]+X[i])/.02**2 for i in range(len(X)-40));ay=max(abs(Y[i+40]-2*Y[i+20]+Y[i])/.02**2 for i in range(len(Y)-40))
    mv=[i/1000 for i in range(len(v)) if v[i]>1]
    g=[b-a for a,b in zip([0]+safe,safe)]
    print(n,'dur',t/1000,'start',[st[0]/100,st[1]/100,st[2]/400,st[3]],'shaper',sh,struct.unpack('<2f',H[44:52]),'X',min(X),max(X),'Y',min(Y),max(Y),'Z',min(Z),max(Z),'Emaxstep',emax,'vmax',round(max(v)),'acc20ms',round(ax),round(ay),'motion',mv[0],mv[-1],'safegap max',round(max(g),2))
    print('   idle ranges:',[ (a,b) for a,b in zip(mv,mv[1:]) if b-a>.3]);print('   ev',ev[:16],len(ev))
