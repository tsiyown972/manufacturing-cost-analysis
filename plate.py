"""双方向条带排样。每条带只排一种边长的正方形，优先减少张数。"""
from io_case import *
from functools import lru_cache

def solve(x,y,edge,gap,sides,qty):
    cols=[(x-2*edge+gap)//(s+gap) for s in sides]
    high=y-2*edge+gap
    lengths=[s+gap for s in sides]
    if min(cols)==0 or max(lengths)>high:raise ValueError('原板过小')
    needs=tuple(math.ceil(q/n) for q,n in zip(qty,cols))
    # 列出不可再插入最小条带的模式。实际只生产仍需要的条带。
    patterns=[p for p in product(*(range(high//s+1) for s in lengths)) if high-min(lengths)<sum(n*s for n,s in zip(p,lengths))<=high]
    paths={}
    @lru_cache(None)
    def dp(a,b,c):
        if not a+b+c:return 0
        dim=0 if a else (1 if b else 2)
        bound=math.ceil((a*lengths[0]+b*lengths[1]+c*lengths[2])/high)
        best=10**8
        for pat in patterns:
            if not pat[dim]:continue
            nxt=(max(0,a-pat[0]),max(0,b-pat[1]),max(0,c-pat[2]))
            cost=1+dp(*nxt)
            if cost<best:
                best=cost;paths[a,b,c]=nxt
                if best==bound:break
        return best
    count=dp(*needs);seq=[];cur=needs
    while any(cur):
        nxt=paths[cur];seq.append([a-b for a,b in zip(cur,nxt)]);cur=nxt
    dp.cache_clear()
    assert len(seq)==count
    return count,seq,cols,x,y
def run():
    sizes=[]
    for model,a,b,c,d,r,h in read('plates'):
        assert a==b==c==d and (r,h)==('10','6')
        sizes.append(int(a))
    assert len(sizes)==3
    results=[];job=[];total=0
    for row in read('plan'):
        key=row[0];qty=list(map(int,row[1:4]));X,Y,E,G=map(int,row[4:8]);T,price,scrap,rate,setup,cycle,margin=map(float,row[8:])
        assert min(qty)>0 and min(E,G)>=0 and min(X,Y)>max(sizes)+2*E and price>=scrap>=0 and 0<=margin<1
        independent=sum(math.ceil(q/(((X-2*E+G)//(s+G))*((Y-2*E+G)//(s+G)))) for q,s in zip(qty,sizes))
        count,plan,cols,x,y=min((solve(u,v,E,G,sizes,qty) for u,v in [(X,Y),(Y,X)]),key=lambda a:a[0])
        assert count<=independent
        remaining=qty.copy()
        for j,pat in enumerate(plan,1):
            offset=E;boxes=[]
            for i,t in enumerate(pat):
                s=sizes[i]
                for _ in range(t):
                    n=min(cols[i],remaining[i]);remaining[i]-=n;assert n
                    job.append([key,j,x,y,offset,s,n,E,G])
                    for k in range(n):
                        u=E+k*(s+G)
                        assert u+s<=x-E and offset+s<=y-E
                        for l,b,z in boxes:assert u>=l+z+G or offset>=b+z+G
                        boxes.append((u,offset,s));total+=1
                    offset+=s+G
        assert remaining==[0,0,0]
        net=sum(q*s*s for q,s in zip(qty,sizes))
        def cost(n):return (n*X*Y*(price-scrap)+net*scrap)*T*2.7e-6+(3*setup+sum(qty)*cycle)*rate/60
        results.append([key,*qty,independent,count,round(net/(X*Y*independent)*100,2),round(net/(X*Y*count)*100,2),round(cost(independent),2),round(cost(count),2),round(cost(independent)-cost(count),2),round(cost(count)/(1-margin),2)])
    save('01_批次报价','批次 250需求 300需求 350需求 独立板数 混排板数 独立利用率% 混排利用率% 独立成本 混排成本 成本差 未税整批报价',results)
    save('01_逐板用料','批次 板序 板长 板宽 行起点Y 工件边长 件数 起点X 间隙',job)
    return [sum(t[5]<t[4] for t in results),sum(t[5] for t in results),total]
if __name__=='__main__': print(run())
