"""Gerak 'hidup' untuk watak MPFB (elak nampak kaku / kartun):
- kaki dipaku ke lantai (IK kaki) -> badan boleh beralih berat, lutut bengkok sendiri
- nafas (dada naik turun), alih berat kiri/kanan perlahan, condong badan
- kepala menoleh ke sasaran ikut masa (dengan lengah leher -> kepala), angguk kecil, gerak mikro
- sasaran IK tangan bergerak ikut kunci masa (gerak isyarat), jari bergerak sedikit
Konvensyen rig (diuji): watak menghadap -Y tempatan; putaran X +ve = tunduk; putaran Y +ve = toleh ke +X tempatan."""
import math, random
import bpy
from mathutils import Vector, Euler, Quaternion

SPINE = ('spine05', 'spine04', 'spine03', 'spine02', 'spine01', 'neck01', 'neck02', 'neck03', 'head')


def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def noise1(t, seed, freqs=((0.23, 1.0), (0.51, 0.5), (1.13, 0.25))):
    """hingar licin (jumlah sinus fasa rawak) dalam [-1,1] lebih kurang"""
    r = random.Random(seed); s = 0.0; a = 0.0
    for f, amp in freqs: s += amp * math.sin(2 * math.pi * f * t + r.uniform(0, 6.28)); a += amp
    return s / a


def track(keys, t):
    """keys: [(t, value_tuple)] -> nilai licin (ease) pada t"""
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = ease((t - t0) / max(1e-6, t1 - t0)); return tuple(a + (b - a) * u for a, b in zip(v0, v1))
    return keys[-1][1]


def clear_keys(rig, N, bones=SPINE):
    for f in range(1, N + 1):
        for bn in bones:
            pb = rig.pose.bones.get(bn)
            if pb is None: continue
            for prop in ('rotation_euler', 'rotation_quaternion'):
                try: pb.keyframe_delete(prop, frame=f)
                except (RuntimeError, TypeError): pass


def pin_feet(rig):
    """IK kaki: buku lali kekal di tempat; lutut ke depan (pole -90 disahkan ujian)."""
    bpy.context.view_layer.update()
    fw = rig.matrix_world.to_3x3() @ Vector((0, -1, 0)); M = rig.matrix_world
    for sd in 'LR':
        t = M @ rig.pose.bones[f'lowerleg02.{sd}'].tail; k = M @ rig.pose.bones[f'lowerleg01.{sd}'].head
        e = bpy.data.objects.new('foot' + sd, None); bpy.context.scene.collection.objects.link(e); e.location = t
        p = bpy.data.objects.new('knee' + sd, None); bpy.context.scene.collection.objects.link(p); p.location = k + fw * 0.8
        ik = rig.pose.bones[f'lowerleg02.{sd}'].constraints.new('IK'); ik.target = e; ik.chain_count = 4; ik.pole_target = p; ik.pole_angle = math.radians(-90)


def body(rig, N, fps, seed=0, lean=0.0, head_pitch=0.0, looks=None, nods=(), sway=0.014, breathe=1.0, shifts=(), energy=1.0, twist=0.0):
    """Animasi badan penuh.
    lean: condong ke depan (darjah, diagih sepanjang tulang belakang). looks: [(t, (yaw, pitch))] darjah, kepala+leher.
    nods: [(t, amp_deg)] angguk. shifts: [(t, side)] alih berat (side -1/+1). twist: pusing badan atas (darjah)."""
    clear_keys(rig, N)
    pin_feet(rig)
    base = rig.location.copy(); M3 = rig.matrix_world.to_3x3(); side_ax = M3 @ Vector((1, 0, 0))
    looks = looks or [(0.0, (0.0, 0.0))]
    # kunci alih berat: nilai sisi licin
    sk = [(0.0, (0.0,))] + [(t, (s,)) for t, s in shifts]
    for f in range(1, N + 1):
        t = (f - 1) / fps
        br = math.sin(2 * math.pi * t / (3.9 + (seed % 3) * 0.3) + seed) * breathe          # nafas ~4 s
        sw = track(sk, t)[0] * sway + noise1(t, seed + 1, ((0.11, 1.0), (0.27, 0.4))) * sway * 0.5 * energy
        rig.location = base + side_ax * sw + Vector((0, 0, -0.012 + 0.0025 * br - abs(sw) * 0.25))
        rig.keyframe_insert('location', frame=f)
        yaw, pit = track(looks, t)
        # leher lengah: kepala sampai dulu, badan atas ikut sedikit
        yd = track(looks, t - 0.25)[0]
        yaw_body = yd * 0.22 + math.copysign(max(0.0, abs(yd) - 60) * 0.45, yd)             # toleh jauh: badan atas ikut pusing
        nod = sum(a * math.sin(min(1.0, max(0.0, (t - t0) / 0.5)) * math.pi * 2) * (1 if 0 <= t - t0 <= 0.5 else 0) for t0, a in nods)
        micro_y = noise1(t, seed + 2, ((0.4, 1.0), (1.1, 0.5), (2.3, 0.25))) * 1.6 * energy
        micro_p = noise1(t, seed + 3, ((0.35, 1.0), (0.9, 0.5), (2.0, 0.25))) * 1.2 * energy
        L0 = track(lean, t)[0] if isinstance(lean, list) else lean
        spine_lean = L0 + br * 0.7 + noise1(t, seed + 4, ((0.15, 1.0), (0.4, 0.4))) * 1.5 * energy
        roll = -sw / max(sway, 1e-6) * 1.5 * (sway > 0)                                      # bahu condong ikut alih berat
        for bn, wl, wy, wr in (('spine05', 0.1, 0.1, 0.3), ('spine04', 0.2, 0.15, 0.3), ('spine03', 0.25, 0.2, 0.2), ('spine02', 0.25, 0.25, 0.1), ('spine01', 0.2, 0.3, 0.1)):
            pb = rig.pose.bones[bn]; pb.rotation_mode = 'XYZ'
            pb.rotation_euler = (math.radians(spine_lean * wl), math.radians((yaw_body + twist) * wy), math.radians(roll * wr))
            pb.keyframe_insert('rotation_euler', frame=f)
        for bn, w in (('neck01', 0.25), ('neck02', 0.15), ('neck03', 0.1), ('head', 0.5)):
            pb = rig.pose.bones[bn]; pb.rotation_mode = 'XYZ'
            pb.rotation_euler = (math.radians((head_pitch + pit + nod + micro_p) * w), math.radians((yaw - yaw_body + micro_y) * w), math.radians(-roll * 0.3 * w))
            pb.keyframe_insert('rotation_euler', frame=f)


def arm_idle(rig, side, N, fps, seed=0, amp=4.0, keys=None):
    """lengan bebas (bukan IK): hayun kecil di bahu + siku; keys [(t,(dx,dy,dz))] darjah tambahan pada upperarm01"""
    bpy.context.view_layer.update()
    base = {}
    for bn in (f'upperarm01.{side}', f'lowerarm01.{side}', f'clavicle.{side}'):
        pb = rig.pose.bones[bn]; pb.rotation_mode = 'QUATERNION'; base[bn] = pb.rotation_quaternion.copy()
    keys = keys or [(0.0, (0.0, 0.0, 0.0))]
    for f in range(1, N + 1, 2):
        t = (f - 1) / fps; extra = track(keys, t)
        for bn, k in ((f'upperarm01.{side}', 1.0), (f'lowerarm01.{side}', 1.4), (f'clavicle.{side}', 0.3)):
            n1 = noise1(t, seed + hash(bn) % 97, ((0.2, 1.0), (0.55, 0.4))) * amp * k
            e = Euler((math.radians(n1 + extra[0] * (k if k != 1.4 else 0.6)), math.radians(extra[1] * (k == 1.0)), math.radians(n1 * 0.3 + extra[2] * (k == 1.0))))
            pb = rig.pose.bones[bn]; pb.rotation_quaternion = base[bn] @ e.to_quaternion(); pb.keyframe_insert('rotation_quaternion', frame=f)


def fingers(rig, side, N, fps, curl=25.0, seed=0, amp=8.0, keys=None):
    """jari: lengkung asas + gerak kecil; keys [(t,(curl,))] tukar genggaman"""
    keys = keys or [(0.0, (curl,))]
    for f in range(1, N + 1, 3):
        t = (f - 1) / fps; c = track(keys, t)[0]
        for i in (2, 3, 4, 5):
            ni = noise1(t, seed + i * 7, ((0.3, 1.0), (0.8, 0.4))) * amp
            for j, k in ((1, 1.0), (2, 1.2), (3, 0.8)):
                pb = rig.pose.bones[f'finger{i}-{j}.{side}']; pb.rotation_mode = 'XYZ'
                pb.rotation_euler = (math.radians((c + ni * (0.6 + 0.1 * i)) * k), 0, 0); pb.keyframe_insert('rotation_euler', frame=f)


def aim(loc, rotz, target, eye=1.62):
    """(yaw, pitch) darjah dari watak di loc (menghadap -Y diputar rotz darjah) ke sasaran dunia"""
    d = Vector(target) - Vector((loc[0], loc[1], eye)); a = math.radians(-rotz)
    x = d.x * math.cos(a) - d.y * math.sin(a); y = d.x * math.sin(a) + d.y * math.cos(a)
    return (math.degrees(math.atan2(x, -y)), math.degrees(math.atan2(-d.z, math.hypot(x, y))))


def wrist_pos(rig, side):
    bpy.context.view_layer.update(); return rig.matrix_world @ rig.pose.bones[f'wrist.{side}'].head


def move(obj, keys, N, fps, jitter=0.0, seed=0, step=2):
    """gerak objek/sasaran IK ikut kunci [(t,(x,y,z))] + gegar tangan kecil"""
    for f in range(1, N + 1, step):
        t = (f - 1) / fps; p = Vector(track(keys, t))
        if jitter: p += Vector((noise1(t, seed, ((0.7, 1), (1.9, 0.5))), noise1(t, seed + 1, ((0.6, 1), (1.7, 0.5))), noise1(t, seed + 2, ((0.8, 1), (2.1, 0.5))))) * jitter
        obj.location = p; obj.keyframe_insert('location', frame=f)
