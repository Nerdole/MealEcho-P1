import sys, json; sys.argv=["x","0"]
src=open("/home/claude/nexus_robot/fsm_manual.py").read().split("def run(")[0]
exec(src)
CM={"AVANCER":0,"GAUCHE":1,"DROITE":2,"ATTENDRE":3}
import itertools
V=[]
pl=lambda s:(0 if s==0 else 1 if s==1 else 2)
def pack(st):
    if st is None: return 0
    rel,plan,dt=st; return 0x8000|rel|(pl(plan[0] if plan[0]>=0 else 2) if False else 0)
def enc(v): return 0 if v==0 else 1 if v==1 else 2
def packs(st):
    rel,plan,dt=st; return 0x8000|rel|(enc(plan[0])<<2)|(enc(plan[1])<<4)|(dt<<6)
states=[None]+[(rel,(fw,rg),dt) for rel in range(4) for fw in (-1,0,1) for rg in (-1,0,1) for dt in range(3)]
for st in states:
    for f,l,r in itertools.product((0,1),repeat=3):
        for fw,rg in (itertools.product((-1,0,1),repeat=2) if st is None else [(0,0)]):
            o=(f,l,r,0,0,fw,rg); c,n=fsm(st,o)
            V.append((0 if st is None else packs(st),f,l,r,fw,rg,CM[c],packs(n)))
open("/home/claude/nexus_robot/deploy/fsm/vectors.h","w").write("static const int V[][8]={"+",".join("{%s}"%",".join(map(str,v)) for v in V)+"};\n#define NV %d\n"%len(V))
print(len(V))
