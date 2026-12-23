import subprocess,collections
def run(*a,f='a.ist'):
    o=subprocess.run(['./h',f,*a],capture_output=True,text=True,timeout=60).stdout
    ax=[[] for _ in range(4)]
    for l in open('all.txt'):
        i,t,d=l.split();ax[int(i)].append((float(t),int(d)))
    return o.strip(),ax
def sp(x,t0,n,w=5000):
    b=collections.Counter(int(t//w) for t,_ in x);k=int(t0*1000//w);return [b.get(i,0)*10//(w//1000) if 0 else round(b.get(i,0)/100/(w/1e6)) for i in range(k,k+n)]
def worststop(x):
    # speed of last 4 steps before a >20ms gap
    r=[]
    for i in range(5,len(x)-1):
        if x[i+1][0]-x[i][0]>20000: r.append(round(4e4/(x[i][0]-x[i-4][0])*1.0/1,1))
    return r
print('NORMAL',run()[0])
for a,t in((('p=1000','r=12000'),1000),(('p=3500','r=15000'),3500)):
    o,x=run(*a);print('PAUSE',a,o);print('  5ms speeds',sp(x[0],t,45))
o,x=run('f=9');print('SDFAIL',o);print(' ',sp(x[0],x[0][-1][0]/1000-230,48))
print('MBL',run('m=0.05')[0]);print('W2M',run('W=0.35')[0])
print('W+M wrong',run('W=0.35','x=0')[0])
print('STOP while parking',run('p=1000','s=1600')[0])
print('PAUSE during unpark',run('p=1000','r=12000','q=13000')[0])
for l in(0,5,10,20,40):
    o,x=run('p=1000','r=12000','l=%d'%l);print('lcd block',l,'ms: X speed right before each stop (mm/s)',worststop(x[0]))
print('FAN',run('a=700,100','b=1500,120',f='f.ist')[0])
