import pyxel as p,json
p.nseed(42)
rows=[]
for n in range(384):
 rows.append([p.noise(n*.072,1.24,.71),p.noise(n*.08,2.4,3.1),p.sin(n*360/79)])
json.dump(rows,open('micro.json','w'))
