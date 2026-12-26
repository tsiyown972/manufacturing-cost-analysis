from io_case import *
def extract(folder,init=False):
    folder=Path(folder)
    def load(name):
        return folder/name
    plates=[]
    for n in (250,300,350):
        path=load(f'VORON_Design_-_2.4Build_Plate_{n}mm.dxf')
        lines=path.read_text(encoding='utf-8',errors='replace').splitlines()
        fields=[(i.strip(),v.strip()) for i,v in zip(lines[::2],lines[1::2])]
        assert fields[fields.index(('9','$INSUNITS'))+1]==('70','4')
        items=[]
        for k,v in fields[fields.index(('2','ENTITIES'))+1:]:
            if k=='0':
                if v=='ENDSEC':break
                items.append({'type':v})
            elif items:items[-1][k]=v
        lens=[];circles=[]
        for t in items:
            if t.get('8')!='Visible (ISO)':continue
            if t['type']=='LINE':lens.append(math.hypot(float(t['10'])-float(t['11']),float(t['20'])-float(t['21'])))
            elif t['type']=='CIRCLE':circles.append(tuple(round(float(t[k]),4) for k in ('10','20')))
        sides=sorted(lens,reverse=True)[:4]
        assert all(abs(x-round(x))<1e-4 for x in sides)
        plates.append([n,*map(round,sides),len(circles),len(set(circles))])
    if init:
        save('plates','model side1 side2 side3 side4 circles centers',plates,DATA)
    assert plates==[list(map(int,z)) for z in read('plates')]
    print('PASS')
if __name__=='__main__':extract(ROOT/'raw')
