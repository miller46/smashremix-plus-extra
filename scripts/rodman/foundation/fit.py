"""Refit the supplied photographed body in its original rest coordinates."""
import bpy
from mathutils import Vector
from scripts.rodman.author_visual_study import tube
from scripts.rodman.create_source import material


def fit(rig):
    objects = bpy.data.objects
    def point(bone):
        return rig.data.bones[bone].head_local.copy()

    def widen(name, origin, factors):
        mesh = objects[name].data
        for vert in mesh.vertices:
            d = vert.co - Vector(origin)
            vert.co = Vector(origin) + Vector(tuple(x*y for x,y in zip(d, factors)))
        mesh.update()

    def thicken(name, start, end, profile, sides=12):
        mesh = objects[name].data
        assert len(mesh.vertices) == len(profile)*sides+2
        axis = (end-start).normalized()
        for i, vert in enumerate(mesh.vertices):
            d = vert.co-start
            delta = d - axis*d.dot(axis)
            if i < sides*len(profile):
                vert.co += delta*(profile[i//sides]-1)
        mesh.update()

    def paint(name, rgb):
        return material('Court_'+name,tuple(c/255 for c in rgb)+(1.0,))

    red = paint('scarlet',(207,22,41))
    white = paint('leather',(247,244,236))
    silver = paint('shadow',(171,180,183))
    carbon = paint('tread',(38,33,36))
    def piece(name, owner, a,b, rings, mat, n=8):
        return tube('Court_'+name,owner,rig,a,b,rings,[mat],sides=n)

    # Keep the photographed head, eyes, crop and UVs. Give the chin room above the collar.
    widen('Rodman_green_original_head',(0,.055,1.685),(1.145,1.12,1.085))
    widen('Rodman_photo_neck',(0,.065,1.6),(1.25,1.28,1.12))
    widen('Rodman_photo_tank',(0,.04,1.33),(1.065,1.15,1.035))
    widen('Rodman_photo_waist',(0,.03,1.24),(1.09,1.16,1.1))
    # Shoulder fabric drops toward the armholes.
    for v in objects['Rodman_photo_tank'].data.vertices:
        if v.co.z > 1.6:
            v.co.z -= .043*(abs(v.co.x)/.245)**2
    for side,sign in [('L',1),('R',-1)]:
        suffix = '_'+side
        arm, elbow, wrist, hip, knee, foot = [point(k+'.'+side) for k in
            ('upper_arm','forearm','hand','thigh','shin','foot')]
        thicken('Rodman_photo_upper_arm'+suffix,arm,elbow,[1.16,1.36,1.33,1.29,1.19])
        thicken('Rodman_photo_forearm'+suffix,elbow,wrist,[1.19,1.27,1.23,1.17])
        thicken('Rodman_photo_thigh'+suffix,hip,knee,[1.24,1.29,1.28,1.24])
        thicken('Rodman_photo_calf'+suffix,knee,foot,[1.21,1.2,1.16,1.2,1.27])
        thicken('Rodman_photo_shorts'+suffix,hip,knee,[1.14,1.18,1.22])
        # Round off the outer shoulder cap and secure the armpit when arms lift.
        obj = objects['Rodman_connected_deltoid'+suffix]
        for v in obj.data.vertices:
            loc = v.co-arm
            loc.y *= 1.16
            loc.z = (loc.z+.035)*1.18-.026
            v.co = arm+loc
        shoulder_mat = obj.data.materials[0]
        piece('Cap'+suffix,'upper_arm.'+side,arm+Vector((0,0,.064)),
              arm+Vector((sign*.027,0,-.148)),
              [(0,.038,.037),(.16,.076,.072),(.48,.095,.091),(.9,.081,.08),(1,.065,.064)],shoulder_mat,10)

        # Build thumb opposition against the existing hand and leave the ball pivot untouched.
        hand = objects['Rodman_photo_hand'+suffix]
        hand_mat = hand.data.materials[0]
        d = (wrist-elbow).normalized()
        for v in hand.data.vertices:
            offset = v.co-wrist
            v.co=wrist+Vector((offset.x*1.02,offset.y*1.68,offset.z*1.26))
            v.co.x -= sign*.043*max(0,-offset.z/.11)**2
        piece('Thumb'+suffix,'hand.'+side,wrist+Vector((0,-.025,-.02)),
              wrist+Vector((-sign*.038,-.087,-.091)),
              [(0,.024,.022),(.4,.029,.027),(.9,.022,.022),(1,.012,.012)],hand_mat,7)
        if side=='L':
            piece('Tape','forearm.L',wrist-d*.086,wrist-d*.022,[(0,.052,.053),(1,.047,.049)],red)
            piece('Trim','forearm.L',wrist-d*.05,wrist-d*.037,[(0,.052,.053),(1,.051,.052)],white)
        # Preserve the old shoe upper. Cover black projection at the toe with a
        # shaped toe box and a separate flat-sole silhouette, including the heel.
        owner='foot.'+side
        sock=objects['Rodman_photo_sock'+suffix]
        sock.data.materials[0]=white
        thicken(sock.name,knee,foot,[1.28,1.27])
        piece('Stripe'+suffix,'shin.'+side,foot+(knee-foot)*.144,foot+(knee-foot)*.165,
              [(0,.058,.058),(1,.059,.059)],red)
        widen('Rodman_photo_shoe'+suffix,foot,(.94,.98,.86))
        for label,mat,z0,z1,s in [('Outsole',carbon,-.056,-.046,.98),
                                  ('Midsole',white,-.046,-.026,1),('Rand',silver,-.026,-.019,.985)]:
            piece(label+suffix,owner,foot+Vector((0,-.058,z0)),foot+Vector((0,-.058,z1)),
                  [(0,.083*s,.155*s),(1,.084*s,.156*s)],mat,12)
        piece('Toebox'+suffix,owner,foot+Vector((0,-.055,-.025)),foot+Vector((0,-.055,.046)),
              [(0,.084,.156),(.51,.081,.153),(.79,.076,.135),(1,.061,.087)],white,12)
        piece('HighTop'+suffix,owner,foot+Vector((0,.007,-.007)),foot+Vector((0,.007,.085)),
              [(0,.078,.091),(.75,.069,.076),(1,.064,.073)],white,10)
        piece('Collar'+suffix,owner,foot+Vector((0,.007,.062)),foot+Vector((0,.007,.077)),
              [(0,.071,.079),(1,.069,.077)],red,10)
        for i in range(3):
            center=foot+Vector((0,-.162+.029*i,.04+.009*i))
            piece('Lace%d'%i+suffix,owner,center-Vector((.045,0,0)),center+Vector((.045,0,0)),
                  [(0,.006,.008),(1,.006,.008)],carbon,5)
        for edge in (-1,1):
            x=edge*.077
            piece('Wing'+str(edge)+suffix,owner,foot+Vector((x,-.115,.002)),
                  foot+Vector((x*.91,.027,.03)),
                  [(0,.006,.005),(1,.012,.017)],red,5)
