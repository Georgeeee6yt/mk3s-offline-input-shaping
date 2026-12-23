exec(open('t.py').read().split("print('NORMAL'")[0])
def T(n,*a,f='a.ist'):
    o,x=run(*a,f=f);print('==',n,a);print('  '+o.replace('\n','\n  '));return x
T('pause in unpark','p=1000','r=12000','q=12500','R=25000')
T('pause at last unpark','p=1000','r=12000','q=17800','R=30000')
T('SD fail','f=9')
T('SD fail while waiting pause','f=9','p=300')
T('fan','a=700,100','b=1500,120',f='f.ist')
T('fan off by user then file','a=700,0',f='f.ist')
T('mbl','m=0.05');T('w2m','W=0.35');T('badpos','W=0.35','x=0')

T('pause->unpark: stop','p=1000','r=12000','s=13000')
T('stop during resume Z','p=1000','r=12000','s=16000')
T('powerloss in park','p=1000','w=6000')
# sweep second pause over whole unpark
bad=0
for q in range(12010,18200,150):
    o,x=run('p=1000','r=12000','q=%d'%q,'R=30000')
    if 'final(XYZE set)=20000,10000,0,0' not in o or 'ret=0' not in o: bad+=1;print(q,o[-300:])
print('unpark pause sweep bad',bad)
bad=0;w=0
import re
for s in range(1010,18200,170):
    o,x=run('p=1000','r=12000','s=%d'%s)
    t=float(re.search(r't=([\d.]+)ms print_stop=1',o).group(1)) if 'print_stop=1' in o else None
    if t is None: bad+=1;print(s,o[-200:])
    else: w=max(w,t-s)
print('stop sweep bad',bad,'worst latency ms',w)
