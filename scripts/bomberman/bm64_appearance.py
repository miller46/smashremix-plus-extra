"""Fitted Hero assets for the R23 arena silhouette, in the existing File layout.

The same rest-space functions feed the editable source meshes and the rigid
vertices. Keep the original joint count, shoe supports, UV seams and variants.
"""
import hashlib
import struct
import numpy as np

from scripts.bomberman import jet_visibility

PARENT = 'dbde06647774cb2421a02c934e693ed9b50f348ed9ebe2e12721bea1df67b46c'
CHARACTER = 'e6d261e4683e3832a2c7eaf6841390542055f562581db3c48684ecc92b52393c'
ACCESSORIES = '17f729717b2ace4d2256b7fbdd387a069fdf6d0d659458000682380339601dc5'
SPRITES = '902248dca7456c0fde8d86ccf2c86dfcf80a52b511604a2f0e25ea465735cce6'
BINDINGS = {
    'BombermanSprites.asm': 'd3ebc5ebff7a3c4c34e2dc4b9c21019c612b7a0d605d1a5c16eda123ce5e9db2',
    'main.asm': '2e827e96f8e849e892a4ee41e9dc57ad87337f141aea1b444aeb7e2abcefc7cc',
    'moves_data.asm': '19aa9bda7e53a79becc78eeb16c2e7b06671f7763a29196508a547854706119e',
}
VERTS = {2: (0x17d8,39), 8: (0x1f80,102), 18: (0x3778,11), 23: (0x3cf0,11)}
LO_BOOTS = {18: (0x8900,11), 23: (0x8e78,11)}
FACES = ['Face','Eyes closed','Pain','Scared','knocked1','Knocked2','Knocked3',
         'Knocked4','Death','Happy','serious']
# The original tip remains inside the opaque disk throughout the spring.
BALL = (0.75, 82., -50.)
GLOVE = 1.17


def fit(joint, xyz, rest):
    """Return the fitted point in the same local axes, before quantization."""
    x,y,z = xyz
    if joint == 8:
        if abs(x) <= 8 and z <= -54 and y >= 60:  # four points at the stem tip
            return x, y + 3, z + 8
        if abs(x) <= 8 and y < 32 and abs(z)<10:  # internal stem base
            return xyz
        p = np.array([x-0.7,y-6,z])
        length = np.linalg.norm(p / [72,70,69])
        # Keep a broad, nearly flat face window and taper the surrounding shell.
        blend = .0 if z >= 54 else .68
        p *= 1 + blend*(1/length-1)
        if z >= 54:
            p[1] *= .92
            p[2] = (59 if abs(x)>10 else 63)
        if y >= 50:
            p[1] += 7 if y>62 else 1
            if z < 54:
                p[2] *= .92
        return p + [.7,6.,0]
    if joint == 2:
        # Lower the bottom of the romper over the thighs. The top point is
        # hidden inside the shell. Give the exposed shoulder more volume.
        if y > 60:
            return x, y + 8, z
        return x*1.17, y-12 if y<-20 else y if y<0 else y+3, z*1.18
    if joint in (18,23):
        X,Y,Z,_ = rest @ np.r_[xyz, 1.]
        s = 1 if joint==18 else -1
        if Y < 2:
            return xyz  # all four original sole points
        if Y>30:
            X,Y,Z = s*(18+1.14*(s*X-18)),43,1
        elif Y>18:
            X,Y,Z = s*16,36,30
        elif Z>0:
            X,Y,Z = s*(16+1.35*(s*X-14)),16,44
        else:
            X,Y,Z = s*(18+1.04*(s*X-18)),17,-24
        return (np.linalg.inv(rest) @ [X,Y,Z,1])[:3]
    raise ValueError(joint)


def texels(kind, data):
    # The model uses RGBA5551. Preserve coverage and the source eye shapes.
    result = bytearray()
    for idx,(v,) in enumerate(struct.iter_unpack('>H',data)):
        r,g,b = [(v>>n)&31 for n in (11,6,1)]
        alpha = v&1
        if kind == 'Buckle':
            if b > r+6:
                r,g,b = 5,8,31
            elif r>20 and g>20:
                r,g,b = 31,27,4
        elif kind in ('Balls','Shoes'):
            if alpha:
                # Compress the hot white specular spot and the deep magenta rim.
                l = (.36*r+.44*g+.20*b)/31
                r,g,b = (min(31,round(13+26*l)),round(1+17*l),round(9+17*l))
        elif alpha and not (r==g==b==31):
            x,y = idx%16,idx//16
            if x>=10 or y<=6 or y>=25 or (x>=8 and (y<9 or y>=23)):
                if r < 15:
                    r,g,b = 24,19,14
                elif r>g:
                    r,g,b = 30,24,17
            elif r >= 23 and r>g:
                r,g,b = 31,27,21
            elif r>g+5 and r>=16:
                r,g,b = 30,24,18
            elif r < 10:
                r,g,b = 1,1,2
        result += struct.pack('>H',r<<11|g<<6|b<<1|alpha)
    return bytes(result)


def materials(raw):
    yield 'Balls', 0xc5f8,34,34
    yield 'Shoes', 0x2f78,32,32
    yield 'Buckle', 0x1578,16,19
    for k,name in enumerate(FACES):
        yield name, (0x3fa0 if not k else 0x5478+1024*(k-1)),16,32


def stage(package, fighter):
    body=(package/'character.bin').read_bytes()
    balls=(package/'sprites.bin').read_bytes()
    if hashlib.sha256(body).hexdigest()!=jet_visibility.R13 or hashlib.sha256(balls).hexdigest()!=SPRITES:
        raise ValueError('Expected the supplied Hero fighter with the R13 jet and original sprite bank')
    char=bytearray(body)
    sprites=bytearray(balls)
    for detail,bank in [('hi',VERTS),('lo',LO_BOOTS)]:
        for joint,(offset,n) in bank.items():
            rest=np.array(fighter.details[detail]['joints'][joint].world)
            for at in range(offset,offset+n*16,16):
                xyz=struct.unpack_from('>3h',body,at)
                point=fit(joint,xyz,rest)
                struct.pack_into('>3h',char,at,*np.rint(point).astype(int))
    # Original native display lists set both RSP light slots on each piece.
    # Lift the dark side and lower direct light by the same amount.
    for index in (0,4,24,28):
        ambient=index>=24
        old=bytes.fromhex('4c4c4c00' if ambient else 'ffffff00')
        new=bytes.fromhex('94949c00' if ambient else 'b7b7af00')
        cmd=struct.pack('>I',0xdb0a0000+index)
        if body.count(cmd+old)<20:
            raise ValueError('Body lighting layout differs')
        char=char.replace(cmd+old,cmd+new)
    for kind,start,w,h in materials(body):
        end=start+2*w*h
        char[start:end]=texels(kind,body[start:end])
        if kind=='Balls':
            sprite_end=0x70+2*w*h
            sprites[0x70:sprite_end]=texels(kind,balls[0x70:sprite_end])
    # Menu uses model quads. Matches use the separate camera-facing File.
    for joint,start,sprite in [(6,0xcf88,0xa00),(12,0xd460,0xb58),(8,0xd100,0xcb0)]:
        row=0x18+{6:0,12:32,8:64}[joint]
        old=np.array(struct.unpack_from('>3f',balls,row))
        center=np.array(BALL) if joint==8 else old
        struct.pack_into('>3f',sprites,row,*center)
        for i in range(6):
            at=start+i*16
            local=np.array(struct.unpack_from('>3h',body,at))
            scale=1 if joint==8 else GLOVE
            pt=center+(local-old)*scale
            struct.pack_into('>3h',char,at,*np.rint(pt).astype(int))
            off=sprite+i*16
            x,y,z=struct.unpack_from('>3h',balls,off)
            struct.pack_into('>3h',sprites,off,round(x*scale),round(y*scale),z)
    return bytes(char),bytes(sprites)


def _source_meshes(fighter):
    import bpy
    from mathutils import Matrix
    game=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
    seen=set()
    for obj in bpy.data.objects:
        if obj.type!='MESH' or 'hi_j' not in obj.name or obj.data.as_pointer() in seen:
            continue
        joint=int(obj.name.split('hi_j')[1][:2])
        if joint not in (2,6,8,12,18,23) or obj.name.endswith(('.001','.002')):
            continue
        seen.add(obj.data.as_pointer())
        rest=np.array(fighter.details['hi']['joints'][joint].world)
        transform=Matrix(rest).inverted() @ game.inverted() @ obj.matrix_world
        yield obj,joint,rest,transform


def _packed_png(raw,start,w,h):
    import zlib
    def chunk(tag,data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
    scan=bytearray()
    for y in reversed(range(h)):
        scan.append(0)
        for x in range(w):
            v=struct.unpack_from('>H',raw,start+2*(y*w+x))[0]
            scan.extend([round((v>>n&31)*255/31) for n in (11,6,1)]+[255*(v&1)])
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))
            +chunk(b'IDAT',zlib.compress(bytes(scan)))+chunk(b'IEND',b''))


def apply_scene(fighter,raw,sprites,out):
    import bpy
    from mathutils import Vector
    for obj,j,rest,transform in _source_meshes(fighter):
        inv=transform.inverted()
        mesh=obj.data
        quad=mesh.materials[0].name=='BombermanBalls'
        if quad:
            center=np.mean([np.array(transform @ v.co) for v in mesh.vertices],axis=0)
            anchor=np.array(struct.unpack_from('>3f',sprites,{6:0x18,12:0x38,8:0x58}[j]))
        for vertex in mesh.vertices:
            point=np.array(transform @ vertex.co)
            if quad:
                q=anchor+(point-center)*(1 if j==8 else GLOVE)
            else:
                q=fit(j,np.rint(point).astype(float),rest)
            vertex.co=inv @ Vector(q)
        mesh.update()
    for kind,start,w,h in materials(raw):
        image=bpy.data.images['Shoes.png.001' if kind=='Shoes' else kind+'.png']
        path=out/(kind+'.png')
        path.write_bytes(_packed_png(raw,start,w,h))
        fresh=bpy.data.images.load(str(path),check_existing=False)
        fresh.pack()
        image.user_remap(fresh)
        bpy.data.images.remove(image)
        fresh.name=kind+'.png'
        fresh.filepath='//materials/'+kind+'.png'


def verify_scene(fighter,raw):
    import bpy
    # All texture variants remain packed in the saved editable scene.
    for kind,start,w,h in materials(raw):
        pixels=bpy.data.images[kind+'.png'].packed_file
        if not pixels or bytes(pixels.data)!=_packed_png(raw,start,w,h):
            raise ValueError('Saved material differs: '+kind)
    for obj,j,rest,transform in _source_meshes(fighter):
        if obj.data.materials[0].name=='BombermanBalls':
            continue
        at,n=VERTS[j]
        pts={struct.unpack_from('>3h',raw,at+16*i) for i in range(n)}
        for v in obj.data.vertices:
            loc=tuple(round(x) for x in transform @ v.co)
            if loc not in pts:
                raise ValueError(f'Saved point differs: {obj.name}, {loc}')


# Spring values are carried on a mesh-free neck joint in movement clips.
# Refresh from the live pose on each draw. The engine may draw several views
# of one tick, so never integrate displacement in the display callback.
SPRING = """        // Only the third sprite belongs to the helmet. Exclude inherited
        // capture and damage animations which use neck translation normally.
        lw t5,0x24(sp)
        lli t6,2
        bne t5,t6,_flex_done
        nop
        lw t5,0x24(s1)
        addiu t6,t5,-0xA
        sltiu t6,t6,4          // Idle, Walk1..3
        bnez t6,_flex
        addiu t6,t5,-0xF
        sltiu t6,t6,13         // Dash through FallAerial
        bnez t6,_flex
        addiu t6,t5,-0x1F
        sltiu t6,t6,2          // Light and heavy land
        bnez t6,_flex
        lli t6,Action.FallSpecial
        beq t5,t6,_flex
        lli t6,Action.LandingAirN
        beq t5,t6,_flex
        lli t6,Action.LandingAirD
        bne t5,t6,_flex_done
        nop
        _flex:
        lw t5,0x14(t4)         // reacquired head's parent
        lw t6,0x914(s1)        // joint 7 + four engine joints
        bne t5,t6,_flex_done
        sltiu t6,t5,2
        bnez t6,_flex_done
        nop
        lwc1 f4,0x1C(t5)
        lwc1 f6,0x20(s2)
        lwc1 f8,0x24(t5)
        lwc1 f10,0x24(s2)
        add.s f4,f4,f6
        add.s f8,f8,f10
        swc1 f4,0x20(s2)
        swc1 f8,0x24(s2)
        _flex_done:
"""


# Native sprite update runs one pose behind fighter animation. Set the head
# turn at the two actual render boundaries instead. A second camera sees
# the same pose, and hit tests always see the unmodified animated skeleton.
GLANCE = """    scope fighter_draw_: {
        li t9,0x800F293C
        j draw_pose_
        lw a1,0x84(a0)
    }

    // a0 = drawn GObj, a1 = Bomberman FTStruct, t9 = native renderer.
    scope draw_pose_: {
        beqz a1,_pass
        nop
        lw t0,8(a1)
        lli t1,Character.id.BOMBERMAN
        bne t0,t1,_pass
        nop
        lw t0,0x24(a1)
        addiu t1,t0,-0xA
        sltiu t1,t1,4          // idle, walks
        bnez t1,_look
        addiu t1,t0,-0xF
        sltiu t1,t1,3          // dash, run, brake
        bnez t1,_look
        lli t1,Action.TurnRun
        bne t0,t1,_pass
        nop
        _look:
        lw t0,0x918(a1)       // joint 8 plus four engine joints
        sltiu t1,t0,2
        bnez t1,_pass
        nop
        lw t2,0x44(a1)
        lw t1,0x34(t0)
        slt t2,r0,t2
        sll t2,t2,31
        sll t3,t1,1
        srl t3,t3,1
        or t3,t3,t2
        beq t3,t1,_pass
        nop
        addiu sp,sp,-0x20
        sw ra,0x14(sp)
        sw t0,0x18(sp)
        sw t1,0x1C(sp)
        jalr t9
        sw t3,0x34(t0)
        lw t0,0x18(sp)
        lw t1,0x1C(sp)
        lw ra,0x14(sp)
        sw t1,0x34(t0)
        jr ra
        addiu sp,sp,0x20
        _pass:
        jr t9
        nop
    }

"""
INSTALL = """        // Leave alternate renderers and an already installed wrapper alone.
        lw t0,0x2C(s0)
        li t1,0x800F293C
        bne t0,t1,_parts
        nop
        li t1,fighter_draw_
        sw t1,0x2C(s0)
        _parts:
"""
ATTACHMENT_DRAW = """        li t9,0x80013E68
        jal draw_pose_
        or a1,v1,r0
"""


def bindings(source):
    main=(source/'main.asm').read_text()
    main=main.replace('ANIM_IDLE,BombermanMoves.quiet,','ANIM_IDLE,BombermanMoves.look_around,')
    moves=(source/'moves_data.asm').read_text()
    moves=moves.replace('quiet:', '''look_around:
Moveset.END_HITBOXES()
blink:
dw 0xAC000000
Moveset.WAIT(80)
dw 0xAC000001
Moveset.WAIT(5)
dw 0xAC000000
Moveset.WAIT(131)
Moveset.GO_TO(blink)
quiet:''',1)
    moves=moves.replace('dw 0xAC000003\nMoveset.WAIT(18)', '''dw 0xAC000003
Moveset.WAIT(4)
dw 0xAC000002
Moveset.WAIT(10)
dw 0xAC000001
Moveset.WAIT(4)''')
    for slot in ('FSMASH','USMASH','DSMASH'):
        label=slot+':\nMoveset.END_HITBOXES()\n'
        n=13 if slot=='USMASH' else 14
        old=f'dw 0xAC00000A\nMoveset.WAIT({n})'
        new=f'dw 0xAC000001\nMoveset.WAIT(3)\ndw 0xAC00000A\nMoveset.WAIT({n-3})'
        if moves.count(label+old)!=1:
            raise ValueError('Unknown smash windup')
        moves=moves.replace(label+old,label+new)
    hook=(source/'BombermanSprites.asm').read_text()
    point='        // Source circular sprites'
    if hook.count(point)!=1 or main.count('ANIM_IDLE,BombermanMoves.look_around,')!=7:
        raise ValueError('Unexpected head or idle binding')
    hook=hook.replace(point,SPRING+point)
    draw = '        jal 0x80013E68 // native root-DObj renderer and camera-aware matrix cache\n        nop\n'
    attach = '        or s2,r0,r0\n        _part:'
    callback = '    scope display_: {'
    if any(hook.count(label) != 1 for label in (draw, attach, callback)):
        raise ValueError('Expected one owned attachment draw and initialization')
    hook = hook.replace(draw, ATTACHMENT_DRAW).replace(attach, INSTALL+attach).replace(callback, GLANCE+callback)
    return {'BombermanSprites.asm':hook.encode(),'main.asm':main.encode(),'moves_data.asm':moves.encode()}


def install(source,study,target,manifest,movement):
    data=bindings(source)
    for name in ('character.bin','sprites.bin'):
        data[name]=(study/name).read_bytes()
    for name,raw in data.items():
        (target/name).write_bytes(raw)
        manifest['files'][name]=hashlib.sha256(raw).hexdigest()
    manifest['arena_revision']=dict(parent_manifest_sha256=PARENT,asset_sha256=movement['asset_sha256'],
        materials='Hero RGBA5551 palette and light revision, unchanged UV maps',
        proportions='Wider torso and taller shoe uppers shorten the exposed legs. Original soles and leg rig.',
        antenna='Counterbalanced neck X/Z offsets animate the head sprite in local Y/Z',
        idle_ticks=216,blink=[80,85],body_sha256=CHARACTER,accessories_sha256=ACCESSORIES)


def verify(manifest,previous,expected):
    r=manifest['arena_revision']
    if (r['parent_manifest_sha256']!=PARENT or r['body_sha256']!=CHARACTER or
            r['accessories_sha256']!=ACCESSORIES or r['idle_ticks']!=216 or
            previous['clips']['IDLE']['ticks']!=216 or r['asset_sha256']!=previous['asset_sha256']):
        raise ValueError('Arena model, accessories or idle phase differs')
    expected.update({'character.bin': CHARACTER, 'sprites.bin': ACCESSORIES, **BINDINGS})
