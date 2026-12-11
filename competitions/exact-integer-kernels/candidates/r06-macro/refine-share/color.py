"""A binary potential hidden in the existing hot intercept, via graph coloring."""
from collections import deque
import numpy as np
from fit import bounds,table,dump,sha,HERE


def color():
    data=bounds()
    L=(data[:,:,0]+1).copy()
    U=data[:,:,2].copy()
    L[L==0]=-10**7
    U[U==2048]=10**7
    cost=np.maximum.reduce([L[:,j,None]-U[None,:,j] for j in range(128)])
    both=np.maximum(cost,cost.T)

    def certificate(w):
        sides=[-1]*len(L)
        parent=[-1]*len(L)
        for i in range(len(L)):
            if sides[i]>=0:
                continue
            todo=deque([i])
            sides[i]=0
            while todo:
                a=todo.popleft()
                for b in np.flatnonzero(both[a]>w).tolist():
                    if sides[b]<0:
                        parent[b]=a
                        sides[b]=1-sides[a]
                        todo.append(b)
                    elif sides[b]==sides[a]:
                        def root(x):
                            path=[]
                            while x>=0:
                                path.append(x)
                                x=parent[x]
                            return path
                        x,y=root(a),root(b)
                        while len(x)>1 and len(y)>1 and x[-2]==y[-2]:
                            x.pop()
                            y.pop()
                        loop=x+y[-2::-1] if len(y)>1 else x
                        assert len(loop)%2==1
                        edges=[]
                        for p,q in zip(loop,loop[1:]+loop[:1]):
                            if cost[p,q]<=w:
                                p,q=q,p
                            j=int(np.argmax(L[p]-U[q]))
                            assert int(L[p,j]-U[q,j])>w
                            edges.append([p,q,j,data[p,j,:2].tolist(),data[q,j,2:].tolist()])
                        return None,edges
        return np.array(sides),None

    l,h=-1,2048
    while h-l>1:
        m=(l+h)//2
        if certificate(m)[0] is None:
            l=m
        else:
            h=m
    bit,_=certificate(h)
    _,loop=certificate(h-1)
    T=[]
    for s in range(2):
        v=L[bit==s].max(axis=0)-h
        z=U[bit==s].min(axis=0)
        assert np.all(v<=z)
        T.extend(((v+z)//2).tolist())
    assert min(T)>-4096 and max(T)<4096
    bank=[]
    for i,(H,B) in enumerate(table()):
        if H:
            k=1+int(bit[i])-(B>>30)
            H-=k<<16
            B+=k<<30
            assert B>>31==int(bit[i])
            a=(H&65535)-65536
            width=abs(a)*32768
            term=((B&255)+((width+65535)>>16))*32768
            assert 0<H<(1<<32)-(1<<18) and width+((term+255)>>8)<(1<<30)-4096
        bank.append([H,B])
    result={"width":h,"odd_cycle_at_width_minus_one":loop,"phase":T,"bank":bank,
            "class_sizes":np.bincount(bit).tolist(),"bounds":sha((HERE/"bounds.jsonl.gz").read_bytes())}
    dump("color.json",result)
    print("binary coloring",h,result["class_sizes"],loop)


if __name__=="__main__":
    color()
