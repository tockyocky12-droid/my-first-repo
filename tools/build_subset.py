"""かごしま森林ナビ 大隅（kagoshima-forest）の地番データ・国有林から、一部の市町村だけの版を作る。
使い方: python3 build_subset.py <kagoshima-forestのフォルダ> <出力フォルダ> <市町村コード...>
data/<コード>/ と index.json・nodata.json・plan*.json、kokuyu/ の該当部分を写す（森林簿などは含まない）。"""
import json,sys,os,shutil
src,dst=sys.argv[1],sys.argv[2];codes=sys.argv[3:]
os.makedirs(os.path.join(dst,'data'),exist_ok=True);os.makedirs(os.path.join(dst,'kokuyu'),exist_ok=True)
idx=json.load(open(os.path.join(src,'data','index.json'),encoding='utf-8'))
ds=[d for d in idx['districts'] if d['m'] in codes]
out={'districts':ds,'search':{k:v for k,v in idx['search'].items() if k in codes}}
for k in idx:
    if k not in out:out[k]=idx[k]
for c in codes:shutil.copytree(os.path.join(src,'data',c),os.path.join(dst,'data',c),dirs_exist_ok=True)
json.dump(out,open(os.path.join(dst,'data','index.json'),'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
nd=json.load(open(os.path.join(src,'data','nodata.json'),encoding='utf-8'));nd['m']={k:v for k,v in nd['m'].items() if k in codes}
json.dump(nd,open(os.path.join(dst,'data','nodata.json'),'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
for f in os.listdir(os.path.join(src,'data')):
    if f.startswith('plan') and f.endswith('.json') and f[4:9] in codes:shutil.copy(os.path.join(src,'data',f),os.path.join(dst,'data',f))
# 範囲（地番データの外枠を少し広げたもの）
x0=min(d['bbox'][0] for d in ds)-0.02;y0=min(d['bbox'][1] for d in ds)-0.02;x1=max(d['bbox'][2] for d in ds)+0.02;y1=max(d['bbox'][3] for d in ds)+0.02
hit=lambda b:not(b[2]<x0 or b[0]>x1 or b[3]<y0 or b[1]>y1)
k=json.load(open(os.path.join(src,'kokuyu','index.json'),encoding='utf-8'))
parts=[p for p in k['parts'] if hit(p['bbox'])]
for p in parts:shutil.copy(os.path.join(src,'kokuyu',p['file']),os.path.join(dst,'kokuyu',p['file']))
names={json.load(open(os.path.join(src,'config.js').replace('config.js','munis.json'),encoding='utf-8'))[c]['name'] for c in codes} if os.path.exists(os.path.join(src,'munis.json')) else set()
rd=json.load(open(os.path.join(src,'kokuyu','roads.geojson'),encoding='utf-8'))
def fb(g):
    cs=g['coordinates'];flat=[]
    def walk(a):
        if isinstance(a[0],(int,float)):flat.append(a)
        else:[walk(x) for x in a]
    walk(cs);xs=[c[0] for c in flat];ys=[c[1] for c in flat];return [min(xs),min(ys),max(xs),max(ys)]
rd['features']=[f for f in rd['features'] if f.get('geometry') and hit(fb(f['geometry']))]
json.dump(rd,open(os.path.join(dst,'kokuyu','roads.geojson'),'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
k2=dict(k);k2['parts']=parts;k2['roads']=len(rd['features'])
k2['bbox']=[min(p['bbox'][0] for p in parts),min(p['bbox'][1] for p in parts),max(p['bbox'][2] for p in parts),max(p['bbox'][3] for p in parts)] if parts else k['bbox']
k2['units']=sum(p.get('count',0) for p in parts)
if 'sum' in k and names:k2['sum']={n:v for n,v in k['sum'].items() if n in names}
json.dump(k2,open(os.path.join(dst,'kokuyu','index.json'),'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print('districts',len(ds),'kokuyu parts',len(parts),'roads',len(rd['features']),'sum',list(k2.get('sum',{}).keys()))
