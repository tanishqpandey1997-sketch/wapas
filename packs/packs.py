"""3D medicine packs. blender -b -P packs.py -- packs|hero samples"""
import os,sys
D0=os.path.dirname(os.path.abspath(__file__)); SRC=os.path.join(D0,'pad.py'); _t=open(SRC).read()
_A=sys.argv[sys.argv.index('--')+1:]; sys.argv=sys.argv[:sys.argv.index('--')+1]+['x','10','10','8','x']; __file__=SRC; exec(compile(_t[:_t.index("WAYS['sky']=")],SRC,'exec'))
kind,spl=_A[0],int(_A[1])
GR,DG,YE,RE,WH,PG='#0d8a58','#1b1c1f','#cfd3d5','#1b1c1f','#ffffff','#dfe2e3'
cache={}
def m(c,r=.34,coat=.35,metal=0,trans=0):
    k=(c,r,metal,trans)
    if k not in cache:
        cache[k]=mat('m%d'%len(cache),c,r,metal=metal,coat=coat,bev=.05)
        if trans: p=cache[k].node_tree.nodes['Principled BSDF']; p.inputs['Transmission Weight'].default_value=trans; p.inputs['IOR'].default_value=1.35
    return cache[k]
class G:
    def __init__(s): s.r=bpy.data.objects.new('g',None); S.collection.objects.link(s.r)
    def add(s,o,c): setm(o,c); o.parent=s.r; return o
    def turn(s,pts,c,sx=1,n=72): return s.add(loft('t',[[(r*sx*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for i in range(n)] for r,z in pts],sharp=40),c)
    def put(s,x=0,y=0,z=0,rx=0,ry=0,rz=0): s.r.location=(x,y,z); s.r.rotation_euler=[math.radians(a) for a in(rx,ry,rz)]; return s
def soft(r,z0,z1,b=.18,n=6): return [(r-b+b*math.sin(math.pi/2*i/n),z0+b-b*math.cos(math.pi/2*i/n)) for i in range(n+1)]+[(r-b+b*math.cos(math.pi/2*i/n),z1-b+b*math.sin(math.pi/2*i/n)) for i in range(n+1)]
def slab(g,w,h,t,r,c,z=0,b=.06):
    pr=[(b-b*math.sin(math.pi/2*i/4),z+b-b*math.cos(math.pi/2*i/4)) for i in range(5)]+[(b-b*math.cos(math.pi/2*i/4),z+t-b+b*math.sin(math.pi/2*i/4)) for i in range(5)]
    return g.add(loft('s',[[(x,y,q) for x,y in rr(w-2*d,h-2*d,max(r-d,.02),12)] for d,q in pr],sharp=40),c)
def pill(g,x,y,c,kind='round',c2=None):
    if kind=='round':
        rg=[(1.18,.12),(1.16,.2)]; g.add(loft('b',[[(x+r*math.cos(2*math.pi*i/48),y+r*math.sin(2*math.pi*i/48),z) for i in range(48)] for r,z in rg]),m('#eef2f0',.22,.6))
        pr=soft(.93,.18,.74,.26); g.add(loft('p',[[(x+r*math.cos(2*math.pi*i/48),y+r*math.sin(2*math.pi*i/48),z) for i in range(48)] for r,z in pr]),m(c,.3,.6)); o=block('l',1.1,.09,.03,.03,.01,z=.73); o.location=(x,y,0); g.add(o,m('#00000','.5') if 0 else m('#d9e2dd' if c==WH else '#ffffff',.5,0))
    else:
        o=slab(g,2.5,1.36,.12,.67,m('#eef2f0',.22,.6),z=.1,b=.04); o.location=(x,y,0)
        for sg,cc in((-1,c),(1,c2)):
            pts=[]; R=.5
            for i in range(9): a=math.pi/2*i/8; pts.append((R*math.sin(a) or .001,.98-R+R*math.cos(a)))
            pts=[(r,z) for r,z in pts]+[(R,0)]
            q=loft('c',[[(x+sg*z,y+r*math.cos(2*math.pi*i/40),.6+r*math.sin(2*math.pi*i/40)*sg) for i in range(40)] for r,z in pts]); g.add(q,m(cc,.22,.8))
def strip(body,pc,kind='round',c2=None):
    g=G(); slab(g,6.3,10,.16,.55,m(body,.3,.4)); 
    for i in range(4):
        for x in(-1.45,1.45): pill(g,x,3.45-i*2.3,pc,kind,c2)
    return g
def syrup():
    g=G(); g.turn(soft(2.5,0,7.1,.5)[:-1]+[(2.2,7.2),(1.5,7.9),(1.15,8.3),(1.15,9)],m('#26272b',.1,1)); g.turn(soft(2.54,1.3,5.5,.04),m(WH,.45,.1)); g.turn(soft(2.56,1.3,2.5,.03),m(GR,.4,.2)); g.turn(soft(1.45,8.7,10.5,.16),m(WH,.35,.4)); cross(g,0,-2.57,4.0,.95,GR); return g
def cross(g,x,y,z,s,c):
    for w,h,dp in((s*1.5,s*.5,.07),(s*.5,s*1.5,.085)):
        o=slab(g,w,h,dp,.05,m(c,.4,.2),b=.02); o.rotation_euler.x=math.pi/2; o.location=(x,y,z)
def vial():
    g=G(); g.turn(soft(2.1,0,5.9,.4)[:-1]+[(1.7,6.1),(1.1,6.7),(1.0,7.3)],m('#e6e9ea',.08,1)); g.turn(soft(2.13,1.0,4.6,.04),m(WH,.45,.1)); g.turn(soft(2.15,3.6,4.6,.03),m(YE,.4,.2)); g.turn(soft(1.4,7.1,7.9,.1),m('#d8dcda',.25,.3,.9)); g.turn(soft(1.5,7.85,8.7,.2),m(RE,.35,.5)); cross(g,0,-2.16,2.3,.7,DG); return g
def tube():
    TB='#f1f2f2'
    g=G(); n=72; R=[]
    for i in range(15):
        t=i/14; z=2.0+7.4*t; a=1.75+.5*t; b=1.75*(1-t)**.8+.09; R.append([(a*math.cos(2*math.pi*k/n),b*math.sin(2*math.pi*k/n),z) for k in range(n)])
    g.add(loft('tu',R,sharp=50),m(TB,.32,.5)); g.turn([(1.1,1.7),(1.75,2.0)],m(TB,.32,.5)); g.turn(soft(1.4,0,1.75,.14),m(DG,.35,.4)); o=slab(g,4.5,.75,.24,.08,m('#aeb3b6',.4,.3)); o.rotation_euler.x=math.pi/2; o.location=(0,.12,9.5)
    o=slab(g,1.9,1.9,.3,.94,m(GR,.4,.2)); o.rotation_euler.x=math.radians(101.5); o.location=(0,-1.36,5.0); return g
def drops():
    g=G(); g.turn(soft(1.75,0,5.4,.45)[:-1]+[(1.4,5.6),(1.0,5.9)],m(WH,.32,.5)); g.turn(soft(1.78,1.1,4.1,.04),m(RE,.4,.3)); g.turn(soft(1.15,5.8,7.0,.12),m(DG,.35,.5)); g.turn([(1.0,6.9),(.62,7.4),(.4,9.0),(.28,9.25),(.001,9.3)],m(DG,.35,.5)); cross(g,0,-1.8,2.6,.62,WH); return g
def lamps(c,k=1):
    x,y,z=c; world(.55*k); area((x-13,y-14,z+13),c,7,1500*k,'#fff6ea'); area((x+16,y-5,z+5),c,6,650*k,'#eafff4',sy=16); area((x+2,y+12,z+15),c,12,900*k); area((x,y-22,z+1),c,9,160*k)
setup(480,480,spl); S.render.film_transparent=True; S.render.image_settings.color_mode='RGBA'
if kind=='packs':
    cam((0,-40,9),(0,0,4.9),92); lamps((0,0,5))
    todo=dict(syrup=syrup,injection=vial,cream=tube,drops=drops,capsule=lambda:strip('#d5d8da',RE,'cap',WH),tablet0=lambda:strip(PG,WH),tablet1=lambda:strip('#33353a',WH),tablet2=lambda:strip('#cfd3d5','#f4f4f4'),tablet3=lambda:strip('#dfe2e3',GR))
    for n,f in todo.items():
        old=set(S.objects); g=f(); flat=n in('capsule','tablet0','tablet1','tablet2','tablet3')
        if flat: g.put(0,0,5,80,-10,-14)
        elif n=='cream': g.put(1.4,0,.6,0,-13,-14)
        else: g.put(0,0,.35 if n=='syrup' else .9,0,0,-10)
        S.render.filepath=os.path.join(D0,'out',n+'.png'); bpy.ops.render.render(write_still=True)
        for o in set(S.objects)-old: bpy.data.objects.remove(o)
else:
    S.render.resolution_x,S.render.resolution_y=1200,900
    cam((0,-44,11),(0,0,5.5),60); lamps((0,0,5),1.15)
    syrup().put(-4.2,1.5,0,0,0,-14); strip(PG,WH).put(1.6,3.2,6.0,78,-9,-10); vial().put(3.6,-3.6,0,0,0,8); tube().put(7.6,.4,0,0,8,6); strip('#33353a',WH).put(-9.2,1.5,5.0,76,14,16); drops().put(-.7,-4.6,0,0,0,-6)
    g=G(); pill(g,0,0,GR,'cap',WH); tray=[o for o in g.r.children if o.name.startswith('s')][0]; bpy.data.objects.remove(tray); g.put(-6.0,-6.4,-.1,0,0,28); g.r.scale=(1.35,)*3
    S.render.filepath=os.path.join(D0,'out/hero.png'); bpy.ops.render.render(write_still=True)
