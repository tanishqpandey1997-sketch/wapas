"""Detent D9 macro pad, built in code. 1 unit = 1 cm.
blender -b -P pad.py -- <scene> <width> <height> <samples> [out] | -- export"""
import bpy, bmesh, math, sys, json, struct, os
from mathutils import Vector
A = sys.argv[sys.argv.index('--')+1:]
HERE = os.path.dirname(os.path.abspath(__file__)); OUTD = os.path.join(HERE, '..', 'render')
W,H,T = 13.0, 8.6, 1.7           # body
KX, KP = -2.55, 1.98             # key block centre, key pitch
NX, NY = 4.05, -1.25             # knob centre
SX, SY, SW, SH = 4.05, 2.35, 3.3, 1.5   # screen
LK=float(A[5]) if len(A)>5 else 1.0
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene

def hexc(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple([x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c]+[1])
def rr(w,h,r,n=10):
    r=min(r,w/2-1e-4,h/2-1e-4); p=[]
    for cx,cy,a in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1):
            t=math.radians(a+90*i/n); p.append((cx+r*math.cos(t),cy+r*math.sin(t)))
    return p
def loft(name, rings, cap=(True,True), sharp=35):
    bm=bmesh.new(); R=[[bm.verts.new(v) for v in r] for r in rings]; n=len(rings[0])
    for a,b in zip(R,R[1:]):
        for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    if cap[0]: bm.faces.new(R[0][::-1])
    if cap[1]: bm.faces.new(R[-1])
    me=bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); S.collection.objects.link(o)
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(sharp)); return o
def block(name,w,h,t,r,f=.18,z=0,steps=6):
    rg=[]
    for i in range(steps+1):
        a=math.pi/2*i/steps; d=f*(1-math.sin(a)); rg.append([(x,y,z+f*(1-math.cos(a))) for x,y in rr(w-2*d,h-2*d,max(r-d,.02))])
    for i in range(steps+1):
        a=math.pi/2*i/steps; d=f*(1-math.cos(a)); rg.append([(x,y,z+t-f+f*math.sin(a)) for x,y in rr(w-2*d,h-2*d,max(r-d,.02))])
    return loft(name,rg)
def cut(o,c):
    m=o.modifiers.new('b','BOOLEAN'); m.object=c; m.operation='DIFFERENCE'; m.solver='EXACT'
    bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(c)
    o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(35))
def cyl(name,r,z0,z1,n=96,x=0,y=0): return loft(name,[[(x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n),z) for i in range(n)] for z in (z0,z1)])
def key(name):
    rg=[]; hgt=.86
    for i in range(9):                        # sides, slightly curved in
        t=i/8; w=1.80-.42*(t**.8); rg.append([(x,y+.03*t,hgt*t*.94) for x,y in rr(w,w,.22+.16*t)])
    for i in range(1,5):                      # soft top edge
        a=math.pi/2*i/4; w=1.38-.10*(1-math.cos(a)); rg.append([(x,y+.03,hgt*(.94+.06*math.sin(a))) for x,y in rr(w,w,.37)])
    for i in range(1,9):                      # scooped top
        k=1-i/8*.985; q=[]
        for x,y in rr(1.28*k,1.28*k,.36*k): q.append((x,y+.03,hgt-.085*(1-(math.hypot(x,y)/.86)**2 if math.hypot(x,y)<.86 else 0)*min(1,i/3)))
        rg.append(q)
    return loft(name,rg,sharp=60)
def knob(name):
    N=60*6; prof=[(1.50,0,0),(1.62,.06,0),(1.66,.10,1),(1.66,1.02,1),(1.62,1.12,.3),(1.55,1.19,0),(1.44,1.22,0),(1.40,1.19,0)]
    rg=[]
    for r,z,k in prof: rg.append([((r+k*.035*math.cos(60*2*math.pi*i/N))*math.cos(2*math.pi*i/N),(r+k*.035*math.cos(60*2*math.pi*i/N))*math.sin(2*math.pi*i/N),z) for i in range(N)])
    for q in (.9,.6,.3,.05): rg.append([(1.40*q*math.cos(2*math.pi*i/N),1.40*q*math.sin(2*math.pi*i/N),1.19-.05*(1-q*q)) for i in range(N)])
    return loft(name,rg,sharp=40)

def pad(tag='', keys=9):
    P={}
    b=block('body'+tag,W,H,T,1.25,.20,z=.28)
    cut(b,block('c1',6.12,6.12,1.2,.42,.02,z=.28+T-.42)); cut(b,cyl('c2',1.80,.28+T-.22,3,x=NX,y=NY)); cut(b,block('c3',SW,SH,1,.30,.02,z=.28+T-.10))
    # the cutters are built at the origin: moved below through data
    P['body']=b
    P['base']=block('base'+tag,W-.5,H-.5,.30,1.05,.06)
    P['screen']=block('screen'+tag,SW-.06,SH-.06,.07,.27,.02,z=.28+T-.09)
    P['well']=block('well'+tag,6.08,6.08,.06,.40,.01,z=.28+T-.43)
    P['screen'].location=(SX,SY,0); P['well'].location=(KX,0,0)
    P['knob']=knob('knob'+tag); P['knob'].location=(NX,NY,.28+T-.16)
    d=block('dot'+tag,.13,.52,.05,.06,.015,z=1.165); d.parent=P['knob']; d.location=(0,.92,0); P['dot']=d
    m=key('keymesh'); P['keys']=[]
    for i in range(9):
        o=bpy.data.objects.new(f'key{i+1}{tag}',m.data); S.collection.objects.link(o)
        o.location=(KX+(i%3-1)*KP,(1-i//3)*KP,.28+T-.30); P['keys'].append(o)
    bpy.data.objects.remove(m)
    cu=bpy.data.curves.new('mark'+tag,'FONT'); cu.body='detent'; cu.size=.40; cu.align_x='RIGHT'; cu.extrude=.002; t=bpy.data.objects.new('mark'+tag,cu); S.collection.objects.link(t)
    t.location=(NX+1.62,-3.72,.28+T+.001); P['mark']=t
    root=bpy.data.objects.new('pad'+tag,None); S.collection.objects.link(root)
    for k,o in P.items():
        for q in (o if k=='keys' else [o]):
            if q.parent is None: q.parent=root
    P['root']=root; return P
# cutters need their real place, so block/cyl for them take an offset
_block=block
def block(name,*a,**k):
    o=_block(name,*a,**k)
    off={'c1':(KX,0),'c3':(SX,SY)}.get(name)
    if off:
        for v in o.data.vertices: v.co.x+=off[0]; v.co.y+=off[1]
    return o

def mat(name,col,rough=.4,metal=0,coat=0,grain=0,emit=None,bev=.035,spec=.5):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; p=n['Principled BSDF']
    p.inputs['Base Color'].default_value=hexc(col); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal; p.inputs['Coat Weight'].default_value=coat; p.inputs['Specular IOR Level'].default_value=spec
    if emit: p.inputs['Emission Color'].default_value=hexc(emit); p.inputs['Emission Strength'].default_value=1
    bv=n.new('ShaderNodeBevel'); bv.samples=4; bv.inputs[0].default_value=bev
    if grain:
        t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=60; t.inputs['Detail'].default_value=3
        c=n.new('ShaderNodeTexCoord'); l.new(c.outputs['Object'],t.inputs['Vector'])
        u=n.new('ShaderNodeBump'); u.inputs['Strength'].default_value=grain; u.inputs['Distance'].default_value=.01; l.new(t.outputs[0],u.inputs['Height']); l.new(bv.outputs[0],u.inputs['Normal']); l.new(u.outputs[0],p.inputs['Normal'])
    else: l.new(bv.outputs[0],p.inputs['Normal'])
    return m
WAYS={ # body, keys, accent key, knob, base, mark
 'bone':dict(body='#e4dfd3',keys='#f4f1ea',key1='#ff4f1a',knob='#ff4f1a',dot='#ffffff',mark='#8c877c'),
 'graphite':dict(body='#2b2c2e',keys='#3b3c3f',key1='#e9e4d8',knob='#e9e4d8',dot='#ff4f1a',mark='#8b8c90'),
 'signal':dict(body='#f2481a',keys='#f1ece1',key1='#242424',knob='#242424',dot='#ff4f1a',mark='#ffd9cc'),
}
def screen_mat(img):
    m=bpy.data.materials.new('scr'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; p=n['Principled BSDF']
    p.inputs['Base Color'].default_value=(.004,.004,.005,1); p.inputs['Roughness'].default_value=.12
    if os.path.exists(img):
        t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img); t.extension='CLIP'
        c=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); l.new(c.outputs['Generated'],mp.inputs[0]); l.new(mp.outputs[0],t.inputs[0])
        l.new(t.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=1.3
    return m
def setm(o,m):
    o.data.materials.clear(); o.data.materials.append(m)
    if o.type=='MESH': o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
def dress(P,way,img=None):
    c=WAYS[way]; put=setm
    put(P['body'],mat('body',c['body'],.42,.0 if way!='graphite' else .35,grain=.12)); put(P['base'],mat('base','#1c1c1d',.6)); put(P['well'],mat('well','#151516',.7))
    put(P['knob'],mat('knob',c['knob'],.40,.0,spec=.35)); put(P['dot'],mat('dot',c['dot'],.4)); put(P['mark'],mat('mark',c['mark'],.5))
    put(P['screen'],screen_mat(img or os.path.join(HERE,'screen.png')))
    k=mat('keys',c['keys'],.5,grain=.10); a=mat('key1',c['key1'],.5,grain=.10)
    P['keys'][0].data=P['keys'][0].data.copy()
    for i,o in enumerate(P['keys']): put(o,a if i==0 else k) if i<2 else None

def area(loc,to,size,pow,col='#ffffff',sy=None):
    d=bpy.data.lights.new('a','AREA'); d.energy=pow; d.size=size; d.color=hexc(col)[:3]
    if sy: d.shape='RECTANGLE'; d.size_y=sy
    o=bpy.data.objects.new('a',d); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def cam(loc,to,lens=70,f=None,focus=None):
    d=bpy.data.cameras.new('c'); d.lens=lens*LK; d.sensor_fit='HORIZONTAL'; o=bpy.data.objects.new('c',d); S.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.camera=o
    if f: d.dof.use_dof=True; d.dof.aperture_fstop=f; d.dof.focus_distance=(Vector(focus or to)-Vector(loc)).length
    return o
def floor(col,rough=.55,wall=True):
    # seamless paper: floor curving up into a wall
    pts=[(-60,0)]+[(22+9*math.sin(a),9-9*math.cos(a)) for a in [math.pi/2*i/16 for i in range(17)]]+[(31,70)]
    if not wall: pts=[(-60,0),(60,0)]
    me=bpy.data.meshes.new('f'); v=[(x,y,z) for y,z in pts for x in (-90,90)]; me.from_pydata(v,[],[(i*2,i*2+1,i*2+3,i*2+2) for i in range(len(pts)-1)]); me.shade_smooth()
    o=bpy.data.objects.new('f',me); S.collection.objects.link(o); m=mat('floor',col,rough,bev=0); m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.25; me.materials.append(m); return o
def world(s,col='#ffffff'):
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=hexc(col); b.inputs[1].default_value=s
def studio(k=1):
    world(.30*k); area((-15,3,16),(0,0,0),6,2500*k,'#fff3e6'); area((15,-9,7),(0,0,1),7,260*k,'#e6eeff'); area((3,17,12),(0,0,1),14,1100*k,sy=2.5) if False else area((3,18,14),(0,2,0),14,800*k,sy=2.5)
def setup(w,h,spl):
    S.render.engine='CYCLES'; S.cycles.samples=spl; S.cycles.use_denoising=True; S.cycles.max_bounces=6; S.cycles.device='GPU'
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
    for d in p.devices: d.use=d.type=='METAL'
    S.render.resolution_x=w; S.render.resolution_y=h; S.render.resolution_percentage=100; S.view_settings.view_transform='Khronos PBR Neutral'; S.view_settings.exposure=.28
    S.render.image_settings.file_format='PNG'; S.render.use_persistent_data=True
WAYS['sky']=dict(body='#9db9cf',keys='#f4f1ea',key1='#ff4f1a',knob='#f4f1ea',dot='#ff4f1a',mark='#5d7488'); WAYS['moss']=dict(body='#5d6b4e',keys='#e4dfd3',key1='#ff4f1a',knob='#2e2f31',dot='#ff4f1a',mark='#c3cbb5')
BG={'sky':'#c3cdd4','moss':'#a9ad9b','bone':'#d9d3c6','graphite':'#6d6f73','signal':'#e9a58c'}
def shot(name):
    if name.startswith('hero'):
        way=name.split('-')[1]; P=pad(); dress(P,way); floor(BG[way]); studio(); P['root'].rotation_euler.z=math.radians(24); cam((2,-31,23),(0,.1,.5),72,f=4,focus=(1,-2,1.5)); return P
    if name.startswith('top'):
        way=name.split('-')[1]; P=pad(); dress(P,way); floor(BG[way],wall=False); studio(); cam((0,-.01,46),(0,0,0),95); return P
    if name=='knob':
        P=pad(); dress(P,'bone'); floor(BG['bone']); studio(); P['root'].rotation_euler.z=math.radians(-28); P['knob'].rotation_euler.z=math.radians(-35); cam((3.4,-15,7.2),(2.3,-1.6,1.75),78,f=2.2,focus=(1.6,-3.9,2.6)); return P
    if name=='trio':
        for i,w in enumerate(('graphite','bone','signal')):
            P=pad(str(i)); dress(P,w); P['root'].rotation_euler=(math.radians(0),0,math.radians(-62)); P['root'].location=((i-1)*10.2,(1-i)*1.6,0)
        floor('#d9d3c6'); studio(1.15); cam((0,-42,34),(0,-.4,0),54); return
    if name=='explode':
        P=pad(); dress(P,'bone'); floor('#d9d3c6'); studio(); P['root'].rotation_euler.z=math.radians(28); P['root'].location.z=.6
        P['body'].location.z=2.6; P['mark'].location.z+=2.6; P['screen'].location.z=3.9; P['well'].location.z=1.2; P['knob'].location.z+=5.0; P['knob'].location.y-=.0
        for i,k in enumerate(P['keys']): k.location.z+=5.4
        sm=mat('sw','#e9e6df',.45); st=mat('st','#ff4f1a',.4)
        for i in range(9):
            q=block('s%d'%i,1.42,1.42,.72,.10,.05); q.data.materials.append(sm); q.parent=P['root']; q.location=(KX+(i%3-1)*KP,(1-i//3)*KP,.28+T+3.3)
            for a,b in ((.42,.14),(.14,.42)):
                e=block('e',a,b,.34,.03,.01,z=.7); e.data.materials.append(st); e.parent=q
        cam((2,-38,19),(0,0,4.4),68); return P
    if name=='press':
        P=pad(); dress(P,'signal'); floor(BG['signal']); studio(); P['root'].rotation_euler.z=math.radians(14); P['keys'][4].location.z-=.34; cam((-4.4,-15,8.4),(-2.2,-.3,1.8),80,f=2.8,focus=(-2.3,-1.6,2.5)); return P
    if name=='box':
        P=pad(); dress(P,'graphite'); floor('#d9d3c6'); studio(1.1); P['root'].location=(0,0,.95); 
        k=mat('kraft','#2a2a2b',.8,grain=.1); fo=mat('foam','#17171a',.95,grain=.5)
        b=block('box',16.4,12,2.5,.35,.05); cut(b,_block('hole',15.7,11.3,3,.25,.01,z=.3)); b.data.materials.clear(); b.data.materials.append(k); b.data.polygons.foreach_set('material_index',[0]*len(b.data.polygons))
        f=block('foam',15.6,11.2,1.55,.2,.04,z=.32); cut(f,_block('hole',W+.12,H+.12,3,1.3,.01,z=.9)); f.data.materials.clear(); f.data.materials.append(fo); f.data.polygons.foreach_set('material_index',[0]*len(f.data.polygons))
        l=block('lid',16.6,12.2,2.2,.35,.05); l.data.materials.clear(); l.data.materials.append(k); l.data.polygons.foreach_set('material_index',[0]*len(l.data.polygons)); l.location=(-15.2,5.2,0); l.rotation_euler.z=math.radians(9)
        cu=bpy.data.curves.new('lt','FONT'); cu.body='detent'; cu.size=2.6; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=.004; t=bpy.data.objects.new('lt',cu); S.collection.objects.link(t); t.parent=l; t.location=(0,0,2.205); cu.materials.append(mat('foil','#ff4f1a',.35,.2))
        for o in (b,f,P['root']): o.rotation_euler.z=math.radians(-12)
        for o in (b,f): o.location.x=3.5
        P['root'].location.x=3.5; cam((-2,-42,36),(-4.6,1.2,.5),50); return P
def export():
    P=pad(); dg=bpy.context.evaluated_depsgraph_get(); out=bytearray(); idx=[]
    L=[(k,P[k]) for k in ('body','base','screen','well','knob','dot','mark')]+[('key',P['keys'][0])]
    for k,o in L:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.calc_loop_triangles(); nn=me.corner_normals; V={}; pos=[]; nor=[]; ix=[]
        for t in me.loop_triangles:
            for li in t.loops:
                v=me.vertices[me.loops[li].vertex_index].co; n=nn[li].vector; q=(round(v.x,3),round(v.y,3),round(v.z,3),round(n.x,2),round(n.y,2),round(n.z,2))
                if q not in V: V[q]=len(V); pos+=q[:3]; nor+=q[3:]
                ix.append(V[q])
        e=dict(name=k,loc=list(o.location),p=[len(out),len(pos)]); out+=struct.pack(f'<{len(pos)}f',*pos)
        e['n']=[len(out),len(nor)]; b=struct.pack(f'<{len(nor)}b',*[max(-127,min(127,round(x*127))) for x in nor]); out+=b+b'\0'*(-len(b)%4)
        e['i']=[len(out),len(ix)]; out+=struct.pack(f'<{len(ix)}I',*ix); idx.append(e); print(k,len(pos)//3,len(ix)//3)
    json.dump(idx,open(os.path.join(HERE,'pad.json'),'w')); open(os.path.join(HERE,'pad.bin'),'wb').write(out); print('bytes',len(out))
def anim(w,h,spl,out,k):
    """9 s at 24 fps: turn the knob, press the keys, change the colours"""
    setup(w,h,spl); S.cycles.max_bounces=4; S.cycles.denoising_use_gpu=True; S.cycles.denoising_prefilter='FAST'; S.cycles.use_adaptive_sampling=False; S.cycles.debug_use_spatial_splits=False; tall=h>w; os.makedirs(out,exist_ok=True)
    P=pad(); dress(P,'bone'); floor('#d9d3c6'); studio(); r=P['root']; c=cam((0,-30,20),(0,0,0),70,f=4); d=c.data
    img=P['screen'].data.materials[0].node_tree.nodes; img=[n for n in img if n.type=='TEX_IMAGE'][0]; im={}
    fm=bpy.data.objects['f'].data.materials[0].node_tree.nodes['Principled BSDF']; kz=P['keys'][0].location.z
    M={n:P[n].data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'] for n in ('body','knob','dot','mark')}; M['keys']=P['keys'][1].data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color']; M['key1']=P['keys'][0].data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color']
    for m in bpy.data.materials:                     # fast version: no bevel shader
        nt=m.node_tree
        for n in [n for n in nt.nodes if n.type=='BEVEL']: nt.nodes.remove(n)
    ease=lambda x:1-(1-min(1,max(0,x)))**3
    def look(loc,to,lens,f,foc): c.location=loc; c.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); d.lens=lens; d.dof.aperture_fstop=f; d.dof.focus_distance=(Vector(foc)-Vector(loc)).length
    for fr in range(216):
        t=fr/24; turn=0
        for i in range(8): turn+=ease((t-.35-i*.28)/.11)
        way='bone'
        if t>=6: turn=8; n=0
        for i in range(5):
            if t>=6.35+i*.42: turn+=ease((t-6.35-i*.42)/.11); way=('graphite','signal','sky','moss','bone')[i]
        lv=42+round(turn)*2 if t<6 else 58+round(turn-8)*2
        for z in ('body','knob','dot','mark','keys','key1'): M[z].default_value=hexc(WAYS[way][z])
        fm.inputs['Base Color'].default_value=hexc(BG[way])
        if lv not in im: im[lv]=bpy.data.images.load(os.path.join(HERE,'screens','%d.png'%lv))
        img.image=im[lv]; P['knob'].rotation_euler.z=math.radians(38-turn*13)
        for i,o in enumerate(P['keys']):
            z=0
            if 3<=t<6:
                for s in (3.35+i*.16,5.15+(8-i)*.035): z=max(z,ease((t-s)/.05)*(1-ease((t-s-.10)/.14)))
            o.location.z=kz-.34*z
        if t<3: r.rotation_euler.z=math.radians(-28+t*1.6); look((3.4,-15,7.2),(3.1,-1.9,2.5) if tall else (2.0,-1.5,1.8),(74 if tall else 66)+t*1.5,2.4,(1.6,-3.9,2.6))
        elif t<6: r.rotation_euler.z=math.radians(16-(t-3)*2); look((-4.0,-16,10.5),((-1.7,-.2,2.3) if tall else (-2.3,-.2,1.7)),(66 if tall else 58)+(t-3)*1.5,3.2,(-2.3,-1.2,2.5))
        else: r.rotation_euler.z=math.radians((58 if tall else 26)-(t-6)*3); look((1.5,-31,26),(0,.0,.5) if not tall else (0,.6,1.0),92 if tall else 62,5.6,(0,-1,1.8))
        S.render.filepath=os.path.join(out,'%04d.png'%fr)
        if fr%k==0 and not os.path.exists(S.render.filepath): bpy.ops.render.render(write_still=True)
if A[0]=='anim': anim(int(A[1]),int(A[2]),int(A[3]),A[4],int(A[5]))
elif A[0]=='export': export()
elif A[0]!='lib':
    n,w,h,spl=A[0],int(A[1]),int(A[2]),int(A[3]); setup(w,h,spl); shot(n); S.render.filepath=A[4] if len(A)>4 else os.path.join(OUTD,n+'.png'); bpy.ops.render.render(write_still=True)
