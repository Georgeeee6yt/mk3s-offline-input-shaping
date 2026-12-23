exec(open('t.py').read().split("print('NORMAL'")[0])
for l in (5,10,20,30,40):
    w=[0,0]
    for o in range(0,250,7):
        _,x=run('p=1000','r=9000','l=%d'%l,'T=250','o=%d'%o)
        for a in(0,1):
            for i in range(5,len(x[a])):
                if (i+1==len(x[a]) or x[a][i+1][0]-x[a][i][0]>20000) and x[a][i][0]>1.3e6 and x[a][i][0]<1.5e7: w[a]=max(w[a],4e4/(x[a][i][0]-x[a][i-4][0]))
    print('LCD block %d ms -> worst speed at park stop X %.0f Y %.0f mm/s'%(l,*w))
