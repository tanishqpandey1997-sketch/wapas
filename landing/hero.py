"""The Wapas arrow as a moving track. blender -b -P hero.py -- w h samples outdir first last [step]"""
import os,sys,math
HERE=os.path.dirname(os.path.abspath(__file__)); W0,H0,SP,OUT,F0,F1=[int(a) if a.isdigit() else a for a in sys.argv[sys.argv.index('--')+1:][:6]]; _r=sys.argv[sys.argv.index('--')+1:]; STEP=int(_r[6]) if len(_r)>6 else 1
P=os.path.join(HERE,'../packs/packs.py'); t=open(P).read(); sys.argv=sys.argv[:sys.argv.index('--')+1]+['x','8']; __file__=P; exec(compile(t[:t.index("setup(480,480,spl)")],P,'exec'))
FR=144; K=3.0; HW=4.9; TOP=1.5; GAP=13
setup(W0,H0,SP); S.cycles.samples=SP; S.cycles.use_adaptive_sampling=True; S.render.use_persistent_data=True; S.render.film_transparent=False
def gp(x,y): return ((x-15.5)*K,(18.6-y)*K)
# path: front straight, bend, back straight to the arrow tip
A=gp(9.4,24); B=gp(18,24); C=gp(18,19); D=gp(18,14); E=gp(8.6,14); R=5*K; L1=B[0]-A[0]; L2=math.pi*R; L3=D[0]-E[0]; LT=L1+L2+L3
def at(s):
    if s<L1: return A[0]+s,A[1],0
    if s<L1+L2: a=-math.pi/2+(s-L1)/R; return C[0]+R*math.cos(a),C[1]+R*math.sin(a),a+math.pi/2
    return D[0]-(s-L1-L2),D[1],math.pi
def stroke(pts,hw,z0,z1,c,f=.5):
    def ring(w,z):
        l,r=[],[]
        for x,y,a in pts: n=(-math.sin(a),math.cos(a)); l.append((x+n[0]*w,y+n[1]*w,z)); r.append((x-n[0]*w,y-n[1]*w,z))
        x,y,a=pts[-1]; e=[(x+w*math.cos(a+math.pi/2-math.pi*i/24),y+w*math.sin(a+math.pi/2-math.pi*i/24),z) for i in range(1,24)]
        x,y,a=pts[0]; b=[(x+w*math.cos(a-math.pi/2-math.pi*i/24),y+w*math.sin(a-math.pi/2-math.pi*i/24),z) for i in range(1,24)]
        return (l+e+r[::-1]+b)[::-1]
    pr=[(hw,z0)]+[(hw-f+f*math.cos(math.pi/2*i/6),z1-f+f*math.sin(math.pi/2*i/6)) for i in range(7)]
    o=loft('st',[ring(w,z) for w,z in pr],sharp=50); setm(o,c); return o
blk=m('#0b0b0c',.62,0)
ss=[at(LT*i/160) for i in range(161)]; stroke(ss,HW,0,TOP,blk)
for sg in(1,-1):
    a=math.atan2(sg,1); stroke([(E[0]+q*5.2*K*math.cos(a),E[1]+q*5.2*K*math.sin(a),a) for q in(0,.5,1)],HW,0,TOP-.012*(2+sg),blk)
# the supplier: a white arch on the bend, open towards the camera
gx,gy,_=at(L1+L2*.5); wh=m('#ececec',.42,.25)
def arch(w,h,r,n=12): return [(w/2,0)]+[(w/2-r+r*math.cos(math.pi/2*i/n),h-r+r*math.sin(math.pi/2*i/n)) for i in range(n+1)]+[(-w/2+r-r*math.sin(math.pi/2*i/n),h-r+r*math.cos(math.pi/2*i/n)) for i in range(n+1)]+[(-w/2,0)]
def extr(pts,y0,y1,c,f=.45):
    def q(d,y): 
        xs=[p[0] for p in pts]; hh=max(p[1] for p in pts); mw=max(xs); return [(gx+p[0]*(1-d/mw),y,p[1]*(1-d/hh)) for p in pts]
    rg=[q(f*(1-math.sin(math.pi/2*i/5)),y0+f*(1-math.cos(math.pi/2*i/5))) for i in range(6)]+[q(f*(1-math.cos(math.pi/2*i/5)),y1-f+f*math.sin(math.pi/2*i/5)) for i in range(6)]
    o=loft('ar',rg,sharp=50); setm(o,c); return o
gw,gh,gd=16.4,16.8,9.5
outer,inner=arch(gw,gh,5.2),arch(gw-4.4,gh-5.6,3.6)
body=loft('gate',[[(gx+x,y,z) for x,z in outer+inner[::-1]] for y in(gy-gd/2,gy+gd/2)],sharp=30); setm(body,wh)
bm=bmesh.new(); bm.from_mesh(body.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(body.data); bm.free()
md=body.modifiers.new('v','BEVEL'); md.width=.4; md.segments=5; md.limit_method='ANGLE'; md.angle_limit=math.radians(50); md.harden_normals=True
ins=m('#050506',.9,0)
bpy.ops.mesh.primitive_plane_add(size=1,location=(gx,gy+1.2,6),rotation=(math.pi/2,0,0)); o=bpy.context.object; o.scale=(gw-3.6,gh-4.6,1); setm(o,ins)
lin=loft('lin',[[(gx+x*.997,y,z*.997) for x,z in inner] for y in(gy-gd/2+1.1,gy+1.2)],cap=(False,False),sharp=50); setm(lin,ins)
FT=bpy.data.fonts.load(os.environ['FONT'])
def word(s,size,c,ext=.04):
    cu=bpy.data.curves.new('w','FONT'); cu.body=s; cu.font=FT; cu.size=size; cu.extrude=ext; cu.align_x='CENTER'; cu.align_y='CENTER'; o=bpy.data.objects.new('w',cu); S.collection.objects.link(o); setm(o,c); return o
sg=stroke([(-3.2,0,0),(3.2,0,0)],1.35,0,.3,m('#0c0c0d',.4,.3),.1); sg.rotation_euler.x=math.pi/2; sg.location=(gx,gy-gd/2+.05,gh-2.75)
w=word('Supplier',1.62,m('#ffffff',.6,0)); w.rotation_euler.x=math.pi/2; w.location=(gx,gy-gd/2-.3,gh-2.75)
# riders: eight slots, four kinds, so the loop closes after four slots
def coin():
    g=G(); gr=m('#0d8a58',.28,.6); lt=m('#e9f6ef',.5,.1)
    for i,(dx,dy) in enumerate(((0,0),(.35,.2),(-.2,-.1))):
        g.add(loft('c',[[(dx+r*math.cos(2*math.pi*k/96),dy+r*math.sin(2*math.pi*k/96),z+i*.98) for k in range(96)] for r,z in((3.0,0),(3.12,.12),(3.12,.78),(3.0,.9))],sharp=30),gr)
    o=loft('ri',[[(-.2+r*math.cos(2*math.pi*k/96),-.1+r*math.sin(2*math.pi*k/96),2.88) for k in range(96)] for r in(2.72,2.56)],cap=(False,False)); g.add(o,lt)
    r=word('₹',3.5,lt,.03); r.parent=g.r; r.location=(-.2,-.1,2.9); return g
kinds=[syrup,lambda:strip('#dfe2e3',GR),vial,lambda:strip('#33353a',WH)]
SL=[(kinds[j%4](),coin(),j) for j in range(8)]; SW=L1+L2*.5+4.2; print('path',LT,'slots',8*GAP)
UN=LT/8
ease=lambda x:max(0,min(1,x))**2*(3-2*max(0,min(1,x)))
def pose(f):
    ph=f/FR
    for g,c,j in SL:
        s=((j+.35)*UN+ph*4*UN)%LT; x,y,a=at(s); pk=s<SW; flat=j%2==1
        k=(.98 if not flat else .92)*ease((s+.6)/2.4); g.put(x,y,TOP+(.05 if flat else 0)+(1-min(1,max(0,(s+.6)/7))**2)*15,0,0,(math.degrees(a)-90 if flat else math.degrees(a)*.35-8)); g.r.scale=(max(k,.001),)*3
        q=1.0*ease((LT-s)/3.6); c.put(x,y,TOP,0,0,-4); c.r.scale=(max(q,.001),)*3; tiny=q<.3
        for o,v in((g,pk),(c,s>SW+.6 and not tiny)):
            for ch in o.r.children: ch.hide_render=not v
bpy.ops.mesh.primitive_plane_add(size=1200,location=(0,0,0)); setm(bpy.context.object,m('#e9e9e9',.75,0))
world(.8,'#ffffff') if world.__code__.co_argcount>1 else world(0.5)
area((-42,-46,64),(0,0,0),34,27000,'#fffaf2'); area((52,-20,30),(4,0,4),22,8000,'#ffffff'); area((0,62,48),(0,0,0),60,9000,'#ffffff')
cam((0,-118,82),(1.5,0,0),57); S.camera.data.shift_y=.118
S.cycles.denoising_use_gpu=True; S.cycles.max_bounces=5; S.cycles.adaptive_threshold=.03
for q in bpy.data.materials:
    if q.node_tree:
        for n in [n for n in q.node_tree.nodes if n.bl_idname=='ShaderNodeBevel']: q.node_tree.nodes.remove(n)
S.view_settings.exposure=float(os.environ.get('EXP','.34'))
os.makedirs(OUT,exist_ok=True)
if os.environ.get('PART'):   # only the moving part, laid over one full frame afterwards
    S.render.use_border=True; S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=.15,.90,0,.66
S.render.use_persistent_data=False   # the cache turned the track flat black on long runs
for f in range(F0,F1,STEP):
    S.render.filepath=os.path.join(OUT,'%04d.png'%f)
    if os.path.exists(S.render.filepath): continue
    pose(f); bpy.ops.render.render(write_still=True)
