# Vlastné tance pre postavičku (VRM Animation .vrma = glTF binárny súbor s rozšírením VRMC_vrm_animation).
# Pohyby sú vymyslené tu (bez cudzích licencií). Spustenie: python scripts/tance_vrma.py → src/postava/tance/*.vrma
# Súradnice VRM 1.0: postava pozerá na +Z, jej ľavá ruka je na +X, hore je +Y. Pokojová póza = T-póza (všetky otočenia nulové).
import json, math, os, struct

FPS = 30
OUT = os.path.join(os.path.dirname(__file__), '..', 'src', 'postava', 'tance')

# kostra (meno, rodič, posun od rodiča v metroch)
KOSTI = [
    ('hips', None, (0, 0.95, 0)), ('spine', 'hips', (0, 0.10, 0)), ('chest', 'spine', (0, 0.15, 0)), ('upperChest', 'chest', (0, 0.12, 0)),
    ('neck', 'upperChest', (0, 0.12, 0)), ('head', 'neck', (0, 0.10, 0)),
    ('leftShoulder', 'upperChest', (0.03, 0.08, 0)), ('leftUpperArm', 'leftShoulder', (0.12, 0, 0)), ('leftLowerArm', 'leftUpperArm', (0.26, 0, 0)), ('leftHand', 'leftLowerArm', (0.24, 0, 0)),
    ('rightShoulder', 'upperChest', (-0.03, 0.08, 0)), ('rightUpperArm', 'rightShoulder', (-0.12, 0, 0)), ('rightLowerArm', 'rightUpperArm', (-0.26, 0, 0)), ('rightHand', 'rightLowerArm', (-0.24, 0, 0)),
    ('leftUpperLeg', 'hips', (0.09, -0.06, 0)), ('leftLowerLeg', 'leftUpperLeg', (0, -0.42, 0)), ('leftFoot', 'leftLowerLeg', (0, -0.42, 0)),
    ('rightUpperLeg', 'hips', (-0.09, -0.06, 0)), ('rightLowerLeg', 'rightUpperLeg', (0, -0.42, 0)), ('rightFoot', 'rightLowerLeg', (0, -0.42, 0)),
]

def q_os(os_, uhol_st):   # kvaternión (x, y, z, w) z osi a uhla v stupňoch
    a = math.radians(uhol_st) / 2; s = math.sin(a); n = math.sqrt(sum(c * c for c in os_)) or 1
    return (os_[0] / n * s, os_[1] / n * s, os_[2] / n * s, math.cos(a))
def q_mul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)
def e(x=0, y=0, z=0):     # Eulerove uhly v stupňoch (najprv Y, potom X, potom Z)
    return q_mul(q_mul(q_os((0, 1, 0), y), q_os((1, 0, 0), x)), q_os((0, 0, 1), z))

S = lambda f, t, d=0: math.sin(2 * math.pi * (f * t + d))     # sínus s frekvenciou f (Hz) a fázou d
def ruky_dole(t, l=0, p=0):   # ruky pri tele (z T-pózy) + navyše l/p stupňov hore
    return {'leftUpperArm': e(z=-72 + l), 'rightUpperArm': e(z=72 - p)}

def tanec_hojdanie(t):        # pohupovanie do rytmu, boky do strán, ruky voľne
    b = 2.0                   # 120 BPM
    r = ruky_dole(t, 10 + 8 * S(b / 2, t), 10 - 8 * S(b / 2, t))
    r.update({'hips': e(z=6 * S(b / 2, t), y=8 * S(b / 4, t)), 'spine': e(z=-4 * S(b / 2, t)), 'head': e(z=-5 * S(b / 2, t), x=4 * S(b, t)),
              'leftLowerArm': e(y=-35), 'rightLowerArm': e(y=35),
              'leftUpperLeg': e(x=-6 * max(0, S(b / 2, t))), 'leftLowerLeg': e(x=12 * max(0, S(b / 2, t))),
              'rightUpperLeg': e(x=-6 * max(0, -S(b / 2, t))), 'rightLowerLeg': e(x=12 * max(0, -S(b / 2, t)))})
    return r, (0, 0.95 - 0.025 * abs(S(b / 2, t)), 0)

def tanec_mavanie(t):         # ruky hore, mávanie nad hlavou zo strany na stranu
    b = 2.0; w = S(b / 2, t)
    r = {'leftUpperArm': e(z=60 + 15 * w), 'rightUpperArm': e(z=-60 + 15 * w), 'leftLowerArm': e(z=20), 'rightLowerArm': e(z=-20),
         'hips': e(z=-7 * w), 'spine': e(z=5 * w), 'chest': e(z=4 * w), 'head': e(z=6 * w),
         'leftUpperLeg': e(x=-5 * max(0, w)), 'rightUpperLeg': e(x=-5 * max(0, -w))}
    return r, (0.04 * w, 0.95 - 0.02 * abs(S(b, t)), 0)

def tanec_tlieskanie(t):      # krok do strany a tlesknutie pred sebou
    b = 2.0; k = S(b / 4, t); tl = 0.5 + 0.5 * S(b / 2, t)
    r = {'leftUpperArm': e(y=-70 * tl, z=-35 + 10 * tl), 'rightUpperArm': e(y=70 * tl, z=35 - 10 * tl),
         'leftLowerArm': e(y=-60 * tl - 20), 'rightLowerArm': e(y=60 * tl + 20),
         'hips': e(y=10 * k), 'spine': e(x=4 * tl), 'head': e(x=6 * tl, y=-6 * k),
         'leftUpperLeg': e(z=8 * max(0, k)), 'rightUpperLeg': e(z=-8 * max(0, -k))}
    return r, (0.08 * k, 0.95 - 0.03 * tl, 0)

def tanec_disko(t):           # disko: pravá ruka do kúta hore, potom dole k ľavému boku
    b = 2.0; f = S(b / 2, t)
    hore = 0.5 + 0.5 * f
    r = {'rightUpperArm': e(z=-70 * hore + 50 * (1 - hore), y=25 * (1 - hore)), 'rightLowerArm': e(y=10 + 50 * (1 - hore)),
         'leftUpperArm': e(z=-65, y=-25), 'leftLowerArm': e(y=-100),   # ľavá ruka v bok
         'hips': e(z=8 * f, y=10 * f), 'spine': e(z=-5 * f), 'head': e(z=-8 * f, y=15 * f),
         'leftUpperLeg': e(x=-10 * max(0, -f)), 'leftLowerLeg': e(x=20 * max(0, -f))}
    return r, (0.03 * f, 0.95 - 0.02 * abs(S(b, t)), 0)

def tanec_skakanie(t):        # poskakovanie s rukami hore na každú dobu
    b = 2.0; s = abs(S(b / 2, t))
    r = {'leftUpperArm': e(z=40 * s - 30), 'rightUpperArm': e(z=-40 * s + 30), 'leftLowerArm': e(y=-40 * (1 - s)), 'rightLowerArm': e(y=40 * (1 - s)),
         'spine': e(x=-4 * s), 'head': e(x=-6 * s),
         'leftUpperLeg': e(x=-15 * (1 - s)), 'leftLowerLeg': e(x=30 * (1 - s)), 'rightUpperLeg': e(x=-15 * (1 - s)), 'rightLowerLeg': e(x=30 * (1 - s)),
         'leftFoot': e(x=-15 * (1 - s)), 'rightFoot': e(x=-15 * (1 - s))}
    return r, (0, 0.95 + 0.07 * s - 0.06 * (1 - s), 0)

def tanec_vlna(t):            # vlna rukami (od ľavej dlane cez ramená po pravú), mierne otáčanie
    b = 1.0
    r = {'leftUpperArm': e(z=10 * S(b, t, 0.0)), 'leftLowerArm': e(z=25 * S(b, t, -0.1)), 'leftHand': e(z=30 * S(b, t, -0.2)),
         'rightUpperArm': e(z=-10 * S(b, t, -0.4)), 'rightLowerArm': e(z=-25 * S(b, t, -0.5)), 'rightHand': e(z=-30 * S(b, t, -0.6)),
         'upperChest': e(z=5 * S(b, t, -0.25)), 'head': e(z=6 * S(b, t, -0.3)), 'hips': e(y=12 * S(b / 4, t), z=4 * S(b, t, 0.2))}
    return r, (0, 0.95 - 0.02 * abs(S(b * 2, t)), 0)

TANCE = {'Hojdanie': (tanec_hojdanie, 4.0), 'Mávanie': (tanec_mavanie, 4.0), 'Tlieskanie': (tanec_tlieskanie, 4.0),
         'Disko': (tanec_disko, 4.0), 'Skákanie': (tanec_skakanie, 4.0), 'Vlna': (tanec_vlna, 4.0)}

def zapis(meno, fn, dlzka):
    n = int(dlzka * FPS) + 1; casy = [i / FPS for i in range(n)]
    snimky = [fn(t) for t in casy]
    pouzite = sorted({k for r, _ in snimky for k in r})
    nodes = []; idx = {}
    for i, (k, rod, pos) in enumerate(KOSTI):
        idx[k] = i; nodes.append({'name': k, 'translation': list(pos)})
    for k, rod, _ in KOSTI:
        if rod: nodes[idx[rod]].setdefault('children', []).append(idx[k])
    data = bytearray(); views = []; acc = []
    def pridaj(hodnoty, typ, pocet, minmax=False):
        off = len(data); data.extend(struct.pack('<%df' % len(hodnoty), *hodnoty))
        while len(data) % 4: data.append(0)
        views.append({'buffer': 0, 'byteOffset': off, 'byteLength': len(hodnoty) * 4})
        a = {'bufferView': len(views) - 1, 'componentType': 5126, 'count': pocet, 'type': typ}
        if minmax: a['min'] = [min(hodnoty)]; a['max'] = [max(hodnoty)]
        acc.append(a); return len(acc) - 1
    a_cas = pridaj(casy, 'SCALAR', n, True)
    samplers = []; channels = []
    for k in pouzite:
        hodn = []
        for r, _ in snimky: hodn.extend(r.get(k, (0, 0, 0, 1)))
        samplers.append({'input': a_cas, 'output': pridaj(hodn, 'VEC4', n), 'interpolation': 'LINEAR'})
        channels.append({'sampler': len(samplers) - 1, 'target': {'node': idx[k], 'path': 'rotation'}})
    poz = []; [poz.extend(p) for _, p in snimky]
    samplers.append({'input': a_cas, 'output': pridaj(poz, 'VEC3', n), 'interpolation': 'LINEAR'})
    channels.append({'sampler': len(samplers) - 1, 'target': {'node': idx['hips'], 'path': 'translation'}})
    gltf = {'asset': {'version': '2.0', 'generator': 'Alexia tance_vrma.py'}, 'extensionsUsed': ['VRMC_vrm_animation'],
            'extensions': {'VRMC_vrm_animation': {'specVersion': '1.0', 'humanoid': {'humanBones': {k: {'node': idx[k]} for k, _, _ in KOSTI}}}},
            'scene': 0, 'scenes': [{'nodes': [idx['hips']]}], 'nodes': nodes,
            'buffers': [{'byteLength': len(data)}], 'bufferViews': views, 'accessors': acc,
            'animations': [{'name': meno, 'samplers': samplers, 'channels': channels}]}
    js = json.dumps(gltf, ensure_ascii=False).encode('utf-8')
    while len(js) % 4: js += b' '
    glb = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(data)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(data), 0x004E4942) + bytes(data)
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, meno + '.vrma'), 'wb').write(glb)
    return len(glb)

if __name__ == '__main__':
    for m, (f, d) in TANCE.items(): print(m, zapis(m, f, d), 'B')
