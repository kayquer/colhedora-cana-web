# Transbordo de cana genérico: trator 4x4 + carreta basculante de transbordo.
# Uso: blender -b --factory-startup --python construir_transbordo.py -- [render]
# Frente = +X, esquerda = +Y, Z para cima. Origem no chão, no centro do conjunto.
import bpy, bmesh, math, sys, random
from mathutils import Vector, Matrix

HELP = r"C:\Users\kayqu\OneDrive\Documents\blender\colhedora_cana\colhedora_helpers.py"
WEB = r"C:\Users\kayqu\Desenvolvimento\colhedora-cana-web"
BLEND = r"C:\Users\kayqu\OneDrive\Documents\blender\colhedora_cana\transbordo.blend"
CAPS = r"C:\Users\kayqu\OneDrive\Documents\blender\colhedora_cana\capturas_transbordo"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

bpy.ops.wm.read_homefile(use_empty=True)
ns = {}
exec(open(HELP, encoding="utf-8").read(), ns)
g = type("G", (), ns)
sc = bpy.context.scene
sc.view_settings.view_transform = "Standard"

# ---------- materiais (sem cores de fabricante) ----------
AZ = g.mat("Azul_Petroleo", (0.025, 0.20, 0.26), 0.25, 0.35)
BR = g.mat("Branco_Trator", (0.80, 0.82, 0.82), 0.1, 0.4)
CZ = g.mat("Cacamba_Cinza", (0.42, 0.47, 0.50), 0.45, 0.45)
CH = g.mat("Chassi_Grafite", (0.06, 0.065, 0.07), 0.4, 0.5)
AC = g.mat("Aco_Usinado", (0.55, 0.56, 0.58), 1.0, 0.3)
BO = g.mat("Borracha", (0.02, 0.02, 0.02), 0, 0.85)
VI = g.mat("Vidro", (0.12, 0.18, 0.2), 0, 0.05)
AM = g.mat("Amarelo_Seguranca", (0.95, 0.75, 0.05), 0, 0.4)
TR = g.mat("Tela_Radiador", (0.1, 0.1, 0.1), 0.8, 0.6)
FA = g.mat("Farol", (1, 1, 0.95), 0, 0.1, emis=(1, 0.97, 0.9))
GI = g.mat("Giroflex", (1, 0.45, 0.0), 0, 0.2, emis=(1, 0.4, 0))
LA = g.mat("Lanterna", (0.9, 0.05, 0.02), 0, 0.3, emis=(1, 0.05, 0.02))
RF = g.mat("Refletor_Ambar", (1.0, 0.5, 0.0), 0, 0.3)
CA = g.mat("Cana_Colmo", (0.55, 0.55, 0.25), 0, 0.6)
CA2 = g.mat("Cana_Tolete_Ponta", (0.42, 0.40, 0.18), 0, 0.7)

def malha(nome, bm, m, pai, loc=(0, 0, 0), liso=False):
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = liso
    return g._ob(nome, me, m, pai, loc)

def revolver(bm, perfil, segs, matriz=Matrix.Identity(4)):
    """Gira um perfil fechado [(raio, y)] em volta do eixo Y (plano XZ)."""
    aneis = []
    for k in range(segs):
        a = 2 * math.pi * k / segs
        aneis.append([bm.verts.new(matriz @ Vector((r * math.cos(a), y, r * math.sin(a)))) for r, y in perfil])
    n = len(perfil)
    for k in range(segs):
        A, B = aneis[k], aneis[(k + 1) % segs]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((A[i], A[j], B[j], B[i]))

def cubo_m(bm, tam, M):
    r = bmesh.ops.create_cube(bm, size=1.0, matrix=M @ Matrix.Diagonal((*tam, 1)))
    return r

RODAS = {}
def roda(nome, loc, r, larg, pai, lado, cor_aro, n_passos, segs=28):
    """Roda com origem no eixo. Rola em Y local: ângulo positivo = topo vai para +X (para a frente).
    As malhas são compartilhadas por tipo de roda; o lado direito usa as mesmas, giradas 180° em Z."""
    e = g.vazio(nome, loc, pai)
    e["giro_eixo"] = "Y"
    e["giro_vel"] = round(1.0 / r, 4)
    chave = (r, larg, n_passos, segs, cor_aro.name)
    if chave not in RODAS:
        modelo = roda_malhas(nome, r, larg, cor_aro, n_passos, segs)
        RODAS[chave] = [(o.data, o.name.split("_")[-1]) for o in modelo]
        for o in modelo: bpy.data.objects.remove(o)
    for me, parte in RODAS[chave]:
        o = bpy.data.objects.new(f"{nome}_{parte}", me); g.link(o); o.parent = e
        if lado < 0: o.rotation_euler = (0, 0, math.pi)
    return e

def roda_malhas(nome, r, larg, cor_aro, n_passos, segs):
    e = None
    lado = 1
    ri = r * 0.6
    w = larg
    feitos = []
    # pneu com garras em V
    bm = bmesh.new()
    perfil = [(ri, -w / 2), (r - 0.08, -w / 2), (r - 0.025, -w / 2 + 0.035), (r - 0.005, -w / 2 + 0.09),
              (r - 0.005, w / 2 - 0.09), (r - 0.025, w / 2 - 0.035), (r - 0.08, w / 2), (ri, w / 2)]
    revolver(bm, perfil, segs)
    hg = 0.045 if r > 0.7 else 0.035
    for k in range(n_passos):
        for s in (1, -1):
            a = 2 * math.pi * (k + (0.5 if s < 0 else 0)) / n_passos
            phi = math.pi / 2 - a
            rad = r - 0.005 + hg / 2
            pos = Vector((rad * math.cos(a), s * w * 0.23, rad * math.sin(a)))
            M = Matrix.Translation(pos) @ Matrix.Rotation(phi, 4, "Y") @ Matrix.Rotation(s * 0.45, 4, "Z")
            cubo_m(bm, (0.085, w * 0.46, hg), M)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    feitos.append(malha(nome + "_Pneu", bm, BO, e, liso=False))
    # aro com prato, cubo e parafusos (prato voltado para fora)
    bm = bmesh.new()
    lad = lado
    perfil_aro = [(ri * 0.25, lad * (w * 0.32)), (ri * 0.98, lad * (w * 0.32)), (ri * 1.0, lad * (w * 0.42)),
                  (ri * 1.0, -lad * (w * 0.42)), (ri * 0.92, -lad * (w * 0.42)), (ri * 0.92, lad * (w * 0.2)),
                  (ri * 0.25, lad * (w * 0.2))]
    if lad < 0:
        perfil_aro = perfil_aro[::-1]
    revolver(bm, perfil_aro, segs)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    feitos.append(malha(nome + "_Aro", bm, cor_aro, e, liso=True))
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=ri * 0.3, radius2=ri * 0.22, depth=0.12,
                          matrix=Matrix.Translation((0, lad * (w * 0.36), 0)) @ Matrix.Rotation(-lad * math.pi / 2, 4, "X"))
    for k in range(6):
        a = 2 * math.pi * k / 6
        bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=0.022, radius2=0.022, depth=0.05,
                              matrix=Matrix.Translation((ri * 0.42 * math.cos(a), lad * (w * 0.34), ri * 0.42 * math.sin(a)))
                              @ Matrix.Rotation(math.pi / 2, 4, "X"))
    feitos.append(malha(nome + "_Cubo", bm, AC, e))
    return feitos

def paralama(nome, cx, cz, R, y, larg, a0, a1, m, pai, segs=18):
    """Faixa em arco (vista lateral) com espessura: para-lama."""
    bm = bmesh.new()
    vs = []
    for i in range(segs + 1):
        a = math.radians(a0 + (a1 - a0) * i / segs)
        x, z = cx + R * math.cos(a), cz + R * math.sin(a)
        vs.append((bm.verts.new((x, y - larg / 2, z)), bm.verts.new((x, y + larg / 2, z))))
    for i in range(segs):
        bm.faces.new((vs[i][0], vs[i + 1][0], vs[i + 1][1], vs[i][1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = malha(nome, bm, m, pai, liso=True)
    s = ob.modifiers.new("Espessura", "SOLIDIFY"); s.thickness = 0.025; s.offset = 1
    return ob

raiz = g.vazio("Transbordo")

# ======================= TRATOR =======================
tr = g.vazio("Trator", pai=raiz)
XRT, RRT, WRT, YRT = 1.55, 0.86, 0.56, 0.98      # roda traseira
XRD, RRD, WRD, YRD = 4.45, 0.60, 0.42, 0.92      # roda dianteira
roda("Trator_Roda_TE", (XRT, YRT, RRT), RRT, WRT, tr, 1, BR, 22)
roda("Trator_Roda_TD", (XRT, -YRT, RRT), RRT, WRT, tr, -1, BR, 22)
roda("Trator_Roda_DE", (XRD, YRD, RRD), RRD, WRD, tr, 1, BR, 17, segs=24)
roda("Trator_Roda_DD", (XRD, -YRD, RRD), RRD, WRD, tr, -1, BR, 17, segs=24)

# chassi, eixos e transmissão
g.caixa("Trator_Chassi", (4.1, 0.62, 0.34), (3.25, 0, 0.78), CH, tr, chanfro=0.03)
g.caixa("Trator_CaixaCambio", (1.2, 0.8, 0.55), (1.6, 0, 0.98), CH, tr, chanfro=0.04)
g.cilindro("Trator_EixoTraseiro", 0.14, 1.5, (XRT, 0, RRT), CH, tr, rot=(math.pi / 2, 0, 0), seg=20)
g.caixa("Trator_EixoDianteiro", (0.28, 1.4, 0.22), (XRD, 0, RRD), CH, tr, chanfro=0.03)
for s in (1, -1):
    g.cilindro(f"Trator_ManganaDianteira_{'E' if s > 0 else 'D'}", 0.11, 0.2, (XRD, s * 0.72, RRD), CH, tr, rot=(math.pi / 2, 0, 0), seg=16)
    g.cilindro(f"Trator_CuboTraseiro_{'E' if s > 0 else 'D'}", 0.2, 0.22, (XRT, s * 0.72, RRT), CH, tr, rot=(math.pi / 2, 0, 0), seg=20)

# capô com perfil inclinado, grade e faróis
capo = g.perfil_extrudado("Trator_Capo", [(2.95, 1.08), (5.32, 1.08), (5.52, 1.45), (5.42, 1.86), (5.1, 1.98), (2.95, 2.02)], 1.02, AZ, tr)
g.bevel_mod(capo, 0.035, 2)
g.caixa("Trator_CapoFaixa_E", (2.4, 0.012, 0.08), (4.1, 0.517, 1.72), BR, tr)
g.caixa("Trator_CapoFaixa_D", (2.4, 0.012, 0.08), (4.1, -0.517, 1.72), BR, tr)
for s in (1, -1):  # grade lateral de ventilação
    for k in range(6):
        g.caixa(f"Trator_GradeLateral_{'E' if s > 0 else 'D'}{k}", (0.5, 0.01, 0.03), (4.7, s * 0.516, 1.25 + k * 0.07), TR, tr)
g.caixa("Trator_Grade", (0.04, 0.84, 0.5), (5.5, 0, 1.42), TR, tr)
for k in range(7):
    g.caixa(f"Trator_GradeBarra{k}", (0.05, 0.86, 0.022), (5.52, 0, 1.2 + k * 0.075), CH, tr)
for s in (1, -1):
    g.caixa(f"Trator_Farol_{'E' if s > 0 else 'D'}", (0.06, 0.2, 0.11), (5.46, s * 0.34, 1.78), FA, tr, chanfro=0.015)
    g.caixa(f"Trator_FarolMoldura_{'E' if s > 0 else 'D'}", (0.05, 0.26, 0.16), (5.43, s * 0.34, 1.78), CH, tr)
# contrapesos dianteiros (lastro em placas) e suporte
g.caixa("Trator_SuporteLastro", (0.3, 0.7, 0.22), (5.62, 0, 0.9), CH, tr)
for k in range(9):
    y = -0.44 + k * 0.11
    g.caixa(f"Trator_Lastro{k + 1}", (0.36, 0.095, 0.48), (5.86, y, 0.98), AZ, tr, chanfro=0.012)
g.cilindro("Trator_LastroBarra", 0.025, 1.05, (5.95, 0, 1.17), AC, tr, rot=(math.pi / 2, 0, 0), seg=10)
g.caixa("Trator_GanchoFrontal", (0.12, 0.12, 0.08), (6.08, 0, 0.82), AM, tr)

# cabine
cab = g.vazio("Trator_Cabine", (1.85, 0, 1.78), tr)
g.caixa("Trator_Cabine_Piso", (1.85, 1.5, 0.1), (0, 0, 0.05), CH, cab)
g.caixa("Trator_Cabine_Base", (1.85, 1.38, 0.32), (0, 0, -0.14), AZ, cab, chanfro=0.03)
for i, (x, y) in enumerate(((0.9, 0.74), (0.9, -0.74), (-0.88, 0.74), (-0.88, -0.74))):
    g.caixa(f"Trator_Cabine_Coluna{i + 1}", (0.07, 0.07, 1.42), (x, y, 0.8), CH, cab)
g.caixa("Trator_Cabine_Teto", (2.0, 1.66, 0.14), (0, 0, 1.56), BR, cab, chanfro=0.05)
g.caixa("Trator_Cabine_TetoTopo", (1.7, 1.4, 0.07), (-0.05, 0, 1.66), BR, cab, chanfro=0.03)
g.caixa("Trator_Cabine_ParaBrisa", (0.02, 1.42, 1.35), (0.93, 0, 0.8), VI, cab, rot=(0, math.radians(-4), 0))
g.caixa("Trator_Cabine_VidroTraseiro", (0.02, 1.42, 1.3), (-0.9, 0, 0.82), VI, cab)
for s in (1, -1):
    l = "E" if s > 0 else "D"
    g.caixa(f"Trator_Cabine_Porta_{l}", (1.7, 0.02, 1.36), (0.01, s * 0.755, 0.8), VI, cab)
    g.caixa(f"Trator_Cabine_PortaMoldura_{l}", (0.04, 0.03, 1.36), (0.05, s * 0.765, 0.8), CH, cab)
    g.barra(f"Trator_Cabine_Puxador_{l}", (-0.05, s * 0.78, 0.65), (-0.05, s * 0.78, 0.85), 0.012, AC, cab, seg=6)
    g.barra(f"Trator_Cabine_BracoRetrovisor_{l}", (0.9, s * 0.76, 1.3), (1.0, s * 1.02, 1.15), 0.018, CH, cab, seg=6)
    g.caixa(f"Trator_Cabine_Retrovisor_{l}", (0.04, 0.2, 0.3), (1.02, s * 1.08, 1.05), CH, cab, chanfro=0.015)
    g.caixa(f"Trator_Cabine_Espelho_{l}", (0.01, 0.17, 0.26), (0.995, s * 1.08, 1.05), VI, cab)
for k, y in enumerate((-0.55, -0.2, 0.2, 0.55)):
    g.caixa(f"Trator_FarolTrab{k + 1}", (0.07, 0.16, 0.09), (1.02, y, 1.52), FA, cab, chanfro=0.01)
for k, y in enumerate((-0.5, 0.5)):
    g.caixa(f"Trator_FarolTraseiro{k + 1}", (0.07, 0.16, 0.09), (-1.02, y, 1.52), FA, cab, chanfro=0.01)
g.cilindro("Trator_Giroflex", 0.075, 0.13, (-0.55, 0.55, 1.77), GI, cab, seg=16)
g.cilindro("Trator_GiroflexBase", 0.09, 0.03, (-0.55, 0.55, 1.71), CH, cab, seg=16)
g.cilindro("Trator_Antena", 0.006, 0.45, (-0.7, -0.6, 1.92), CH, cab, seg=6)
# interior
g.caixa("Trator_Banco", (0.45, 0.5, 0.12), (-0.3, 0, 0.5), BO, cab, chanfro=0.03)
g.caixa("Trator_BancoEncosto", (0.1, 0.5, 0.6), (-0.52, 0, 0.82), BO, cab, chanfro=0.03)
g.barra("Trator_ColunaDirecao", (0.65, 0, 0.12), (0.4, 0, 0.85), 0.035, CH, cab)
g.cilindro("Trator_Volante", 0.19, 0.035, (0.38, 0, 0.88), BO, cab, rot=(0, math.radians(-55), 0), seg=24)
g.caixa("Trator_Console", (0.45, 0.15, 0.45), (-0.2, -0.45, 0.4), CH, cab)
g.caixa("Trator_Monitor", (0.04, 0.22, 0.16), (0.55, -0.5, 0.95), CH, cab, rot=(0, math.radians(-20), 0))

# escapamento vertical e pré-filtro
g.cilindro("Trator_Escapamento", 0.06, 1.55, (2.85, -0.42, 2.7), AC, tr, seg=16)
g.cilindro("Trator_Escapamento_Abafador", 0.1, 0.5, (2.85, -0.42, 2.25), CH, tr, seg=16)
g.cilindro("Trator_Escapamento_Ponta", 0.065, 0.12, (2.85, -0.42, 3.5), CH, tr, seg=16, r2=0.075)
g.cilindro("Trator_PreFiltro", 0.08, 0.7, (2.85, 0.42, 2.35), CH, tr, seg=16)
g.cilindro("Trator_PreFiltro_Copo", 0.12, 0.16, (2.85, 0.42, 2.76), BO, tr, seg=16)
# tanque e caixa de baterias
g.caixa("Trator_Tanque", (0.7, 0.32, 0.6), (2.9, 0.62, 1.18), AZ, tr, chanfro=0.06)
g.cilindro("Trator_Tanque_Bocal", 0.05, 0.06, (3.05, 0.62, 1.51), CH, tr, seg=12)
g.caixa("Trator_Baterias", (0.6, 0.3, 0.4), (2.9, -0.62, 1.08), CH, tr, chanfro=0.03)
# escada e corrimão (lado esquerdo)
for k in range(3):
    g.caixa(f"Trator_Escada_Degrau{k + 1}", (0.3, 0.26, 0.035), (2.6, 0.92, 0.55 + k * 0.38), CH, tr)
g.barra("Trator_Escada_Lateral1", (2.45, 0.92, 0.45), (2.45, 0.92, 1.72), 0.02, CH, tr, seg=8)
g.barra("Trator_Escada_Lateral2", (2.75, 0.92, 0.45), (2.75, 0.92, 1.72), 0.02, CH, tr, seg=8)
g.barra("Trator_Corrimao", (2.78, 0.8, 1.9), (2.78, 0.8, 2.9), 0.02, AM, tr, seg=8)
# para-lamas
for s in (1, -1):
    l = "E" if s > 0 else "D"
    paralama(f"Trator_ParalamaTraseiro_{l}", XRT, RRT, RRT + 0.12, s * YRT, WRT + 0.12, 8, 172, AZ, tr)
    g.caixa(f"Trator_ParalamaTraseiro_Luz_{l}", (0.06, 0.08, 0.08), (XRT - 0.95, s * (YRT + 0.2), RRT + 0.1), LA, tr)
    paralama(f"Trator_ParalamaDianteiro_{l}", XRD, RRD, RRD + 0.1, s * YRD, WRD + 0.1, 25, 150, CH, tr)
    g.barra(f"Trator_ParalamaDianteiro_Suporte_{l}", (XRD, s * (YRD - 0.25), RRD), (XRD, s * (YRD - 0.05), RRD + 0.55), 0.025, CH, tr, seg=6)
# engate de três pontos e barra de tração
g.caixa("Trator_BarraTracao", (0.95, 0.12, 0.08), (0.75, 0, 0.55), AC, tr)
g.cilindro("Trator_PinoEngate", 0.03, 0.22, (0.35, 0, 0.6), AC, tr, seg=10)
for s in (1, -1):
    g.barra(f"Trator_BracoInferior_{'E' if s > 0 else 'D'}", (1.2, s * 0.35, 0.72), (0.55, s * 0.42, 0.55), 0.035, CH, tr, seg=8)
g.barra("Trator_TerceiroPonto", (1.15, 0, 1.25), (0.6, 0, 1.15), 0.035, AC, tr, seg=8)

# ======================= CARRETA =======================
ca = g.vazio("Carreta", pai=raiz)
X0, X1 = -5.55, -0.65          # caçamba (traseira, frente)
ZB, ZT = 1.32, 3.42            # fundo e boca
YB, YT = 1.02, 1.28            # meia-largura no fundo e na boca
ca["boca_y"] = ZT
# chassi
for s in (1, -1):
    g.caixa(f"Carreta_Longarina_{'E' if s > 0 else 'D'}", (5.3, 0.14, 0.24), (-3.05, s * 0.55, 1.12), CH, ca, chanfro=0.015)
for k, x in enumerate((-5.3, -4.4, -3.1, -1.9, -0.8)):
    g.caixa(f"Carreta_Travessa{k + 1}", (0.12, 1.24, 0.16), (x, 0, 1.12), CH, ca)
# cabeçalho em "A" até o pino de engate e macaco de apoio
HITCH = Vector((0.35, 0, 0.62))
for s in (1, -1):
    g.barra(f"Carreta_Cabecalho_{'E' if s > 0 else 'D'}", (-0.75, s * 0.55, 1.1), (HITCH.x - 0.25, s * 0.06, HITCH.z + 0.06), 0.06, CH, ca, seg=10)
g.caixa("Carreta_Olhal", (0.35, 0.16, 0.08), (HITCH.x - 0.12, 0, HITCH.z + 0.03), AC, ca)
g.cilindro("Carreta_Macaco", 0.045, 0.75, (-0.25, 0.32, 0.72), AM, ca, seg=10)
g.cilindro("Carreta_Macaco_Pe", 0.12, 0.03, (-0.25, 0.32, 0.33), CH, ca, seg=12)
g.barra("Carreta_Mangueiras", (-0.6, -0.2, 1.05), (0.3, -0.1, 0.8), 0.015, BO, ca, seg=6)

# caçamba: tronco de pirâmide aberto em cima, com espessura
bm = bmesh.new()
inf = [bm.verts.new(v) for v in ((X0 + 0.08, -YB, ZB), (X1 - 0.08, -YB, ZB), (X1 - 0.08, YB, ZB), (X0 + 0.08, YB, ZB))]
sup = [bm.verts.new(v) for v in ((X0, -YT, ZT), (X1, -YT, ZT), (X1, YT, ZT), (X0, YT, ZT))]
bm.faces.new(inf[::-1])
for i in range(4):
    j = (i + 1) % 4
    bm.faces.new((inf[i], inf[j], sup[j], sup[i]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
caca = malha("Carreta_Cacamba", bm, CZ, ca)
sol = caca.modifiers.new("Espessura", "SOLIDIFY"); sol.thickness = 0.04; sol.offset = -1
g.bevel_mod(caca, 0.02, 2)

def lado_y(z):
    t = (z - ZB) / (ZT - ZB)
    return YB + (YT - YB) * t

ang = math.atan2(YT - YB, ZT - ZB)
# nervuras verticais nas laterais
nx = 9
for s in (1, -1):
    l = "E" if s > 0 else "D"
    for k in range(nx):
        x = X0 + 0.25 + k * (X1 - X0 - 0.5) / (nx - 1)
        zc = (ZB + ZT) / 2
        g.caixa(f"Carreta_Nervura_{l}{k + 1}", (0.07, 0.06, ZT - ZB - 0.1), (x, s * (lado_y(zc) + 0.05), zc), AZ, ca, rot=(-s * ang, 0, 0))
    # faixas horizontais (reforço) e faixa refletiva
    for z, nome in ((ZB + 0.55, "Baixa"), (ZB + 1.4, "Alta")):
        g.caixa(f"Carreta_Reforco{nome}_{l}", (X1 - X0, 0.05, 0.08), ((X0 + X1) / 2, s * (lado_y(z) + 0.06), z), AZ, ca, rot=(-s * ang, 0, 0))
    for k in range(6):
        x = X0 + 0.35 + k * 0.85
        g.caixa(f"Carreta_Refletiva_{l}{k + 1}", (0.4, 0.01, 0.06), (x, s * (lado_y(ZB + 0.25) + 0.035), ZB + 0.25), RF if k % 2 else BR, ca, rot=(-s * ang, 0, 0))
# nervuras nas paredes da frente e de trás
for xf, nome in ((X1, "Frente"), (X0, "Tras")):
    sx = 1 if nome == "Frente" else -1
    for k in range(4):
        y = -0.75 + k * 0.5
        g.caixa(f"Carreta_Nervura{nome}{k + 1}", (0.06, 0.07, ZT - ZB - 0.1), (xf + sx * 0.06, y, (ZB + ZT) / 2), AZ, ca, rot=(0, sx * math.atan2(0.08, ZT - ZB), 0))
# borda superior (tubo em volta da boca)
cantos = [(X0, -YT), (X1, -YT), (X1, YT), (X0, YT)]
for i in range(4):
    a, b = cantos[i], cantos[(i + 1) % 4]
    g.barra(f"Carreta_Borda{i + 1}", (a[0], a[1], ZT + 0.03), (b[0], b[1], ZT + 0.03), 0.05, AZ, ca, seg=10)
for i, (x, y) in enumerate(cantos):
    g.cilindro(f"Carreta_BordaCanto{i + 1}", 0.065, 0.12, (x, y, ZT + 0.03), AZ, ca, seg=12)
# defletor de carga na frente (aba inclinada) e escada de inspeção
g.caixa("Carreta_Defletor", (0.04, 2.3, 0.45), (X1 + 0.1, 0, ZT + 0.18), AZ, ca, rot=(0, math.radians(-25), 0))
for k in range(5):
    g.caixa(f"Carreta_EscadaInspecao{k + 1}", (0.04, 0.38, 0.03), (X1 + 0.14, -0.7, ZB + 0.2 + k * 0.4), AM, ca)

# pistões de basculamento (descarga lateral) e articulações
for k, x in enumerate((-1.45, -4.75)):
    g.barra(f"Carreta_PistaoCamisa{k + 1}", (x, -0.45, 1.18), (x, 0.25, 1.62), 0.075, CH, ca, seg=14)
    g.barra(f"Carreta_PistaoHaste{k + 1}", (x, 0.25, 1.62), (x, 0.62, 1.86), 0.04, AC, ca, seg=12)
    g.caixa(f"Carreta_Articulacao{k + 1}", (0.16, 0.12, 0.12), (x, YB - 0.1, ZB - 0.02), CH, ca)

# rodado tandem com rodas duplas
XE1, XE2, RR, WR = -2.55, -3.75, 0.56, 0.34
g.caixa("Carreta_Balancim_E", (1.5, 0.12, 0.16), ((XE1 + XE2) / 2, 0.48, RR + 0.08), CH, ca)
g.caixa("Carreta_Balancim_D", (1.5, 0.12, 0.16), ((XE1 + XE2) / 2, -0.48, RR + 0.08), CH, ca)
for e_i, xe in ((1, XE1), (2, XE2)):
    g.cilindro(f"Carreta_Eixo{e_i}", 0.07, 2.0, (xe, 0, RR), CH, ca, rot=(math.pi / 2, 0, 0), seg=14)
    for s in (1, -1):
        l = "E" if s > 0 else "D"
        roda(f"Carreta_Roda_{e_i}{l}I", (xe, s * 0.76, RR), RR, WR, ca, s, BR, 14, segs=20)
        roda(f"Carreta_Roda_{e_i}{l}X", (xe, s * 1.11, RR), RR, WR, ca, s, BR, 14, segs=20)
for s in (1, -1):
    l = "E" if s > 0 else "D"
    g.caixa(f"Carreta_Paralama_{l}", (2.75, 0.72, 0.03), ((XE1 + XE2) / 2, s * 0.93, ZB - 0.11), CH, ca)
    g.caixa(f"Carreta_ParalamaAba_{l}", (0.03, 0.72, 0.35), (XE2 - 0.72, s * 0.93, ZB - 0.3), BO, ca)
# lanternas traseiras e para-choque
g.caixa("Carreta_ParaChoque", (0.1, 2.0, 0.12), (X0 - 0.12, 0, 0.75), AM, ca)
for s in (1, -1):
    g.barra(f"Carreta_ParaChoque_Suporte_{'E' if s > 0 else 'D'}", (X0 + 0.25, s * 0.55, 1.05), (X0 - 0.1, s * 0.55, 0.78), 0.03, CH, ca, seg=6)
    for k, mt in enumerate((LA, RF, LA)):
        g.caixa(f"Carreta_Lanterna_{'E' if s > 0 else 'D'}{k + 1}", (0.04, 0.14, 0.09), (X0 - 0.06, s * (0.6 + k * 0.17), 1.2), mt, ca, chanfro=0.01)

# monte de toletes: origem na base (a página escala Z de 0 a 1)
random.seed(4)
H = ZT - ZB + 0.28
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=22, y_segments=10, size=0.5)
xs0, xs1 = X0 + 0.14, X1 - 0.14
gx = [v.co.x for v in bm.verts]; gy = [v.co.y for v in bm.verts]
for v in bm.verts:   # grade normalizada para [0,1]: leva para o fundo da caçamba
    u = (v.co.x - min(gx)) / (max(gx) - min(gx)); w = (v.co.y - min(gy)) / (max(gy) - min(gy))
    v.co = Vector((xs0 + (xs1 - xs0) * u, (-YB + 0.06) + 2 * (YB - 0.06) * w, 0.0))
base_faces = list(bm.faces)
ext = bmesh.ops.extrude_face_region(bm, geom=base_faces)
novos = [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]
cx = (xs0 + xs1) / 2
for v in novos:
    nxv = (v.co.x - cx) / ((xs1 - xs0) / 2)
    nyv = v.co.y / (YB - 0.06)
    domo = 1 - 0.55 * (abs(nxv) ** 4) - 0.45 * (abs(nyv) ** 3)
    z = (ZT - ZB) * 0.93 + 0.32 * domo + random.uniform(-0.035, 0.035)
    v.co.z = z
    v.co.y *= (lado_y(ZB + z) - 0.05) / (YB - 0.06)
for f in base_faces:
    f.normal_flip()
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
monte = malha("Carreta_Monte", bm, CA, ca, loc=(0, 0, ZB + 0.02))
# toletes soltos no topo do monte (filhos do monte: escalam junto)
me_t = bpy.data.meshes.new("Tolete")
bmt = bmesh.new()
bmesh.ops.create_cone(bmt, cap_ends=True, segments=6, radius1=0.028, radius2=0.028, depth=0.28,
                      matrix=Matrix.Rotation(math.pi / 2, 4, "Y"))
bmt.to_mesh(me_t); bmt.free(); me_t.materials.append(CA2)
toletes = bmesh.new()
for k in range(70):
    u, w = random.random(), random.random()
    x = xs0 + 0.2 + (xs1 - xs0 - 0.4) * u
    y = (-YB + 0.25) + 2 * (YB - 0.25) * w
    nxv = (x - cx) / ((xs1 - xs0) / 2); nyv = y / (YB - 0.06)
    z = (ZT - ZB) * 0.93 + 0.32 * (1 - 0.55 * abs(nxv) ** 4 - 0.45 * abs(nyv) ** 3) + 0.02
    Mt = Matrix.Translation((x, y * (lado_y(ZB + z) - 0.05) / (YB - 0.06), z)) @ Matrix.Rotation(random.uniform(0, 6.28), 4, "Z") @ Matrix.Rotation(random.uniform(-0.3, 0.3), 4, "X")
    bmesh.ops.create_cone(toletes, cap_ends=True, segments=5, radius1=0.028, radius2=0.028, depth=0.28,
                          matrix=Mt @ Matrix.Rotation(math.pi / 2, 4, "Y"))
mt_ob = malha("Carreta_Monte_Toletes", toletes, CA2, monte)

# ---------- curvas -> malha (não há curvas; garantia) e salvar ----------
for o in list(bpy.data.objects):
    if o.type == "CURVE":
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        n = bpy.data.objects.new(o.name + "_m", me); g.link(n)
        n.parent = o.parent; n.matrix_basis = o.matrix_basis.copy()
        nome = o.name; bpy.data.objects.remove(o); n.name = nome

# sombreamento liso com arestas vivas por ângulo: menos vértices duplicados no glTF
LIM = math.radians(35)
feitas = set()
for o in bpy.data.objects:
    if o.type != "MESH" or o.data.name in feitas:
        continue
    feitas.add(o.data.name)
    b = bmesh.new(); b.from_mesh(o.data)
    for f in b.faces:
        f.smooth = True
    for e in b.edges:
        e.smooth = not (len(e.link_faces) != 2 or e.calc_face_angle(0) > LIM)
    b.to_mesh(o.data); b.free()

bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
tris = 0; vs = []
for o in bpy.data.objects:
    if o.type == "MESH":
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); tris += len(me.loop_triangles)
        vs += [o.matrix_world @ v.co for v in me.vertices]; e.to_mesh_clear()
xs = [v.x for v in vs]; ys = [v.y for v in vs]; zs = [v.z for v in vs]
print(f"[transbordo] objetos={len(bpy.data.objects)} tris={tris} x {min(xs):.2f}..{max(xs):.2f} (C {max(xs)-min(xs):.2f}) "
      f"L {max(ys)-min(ys):.2f} A {max(zs):.2f} boca_y={ZT}")
for o in sorted([o for o in bpy.data.objects if "giro_vel" in o], key=lambda o: o.name):
    print(f"[roda] {o.name} giro_eixo={o['giro_eixo']} giro_vel={o['giro_vel']} r={1/o['giro_vel']:.3f} pos={tuple(round(c,2) for c in o.location)}")

bpy.ops.export_scene.gltf(filepath=WEB + r"\models\transbordo.glb", export_format="GLB", export_extras=True,
                          export_apply=True, export_yup=True, export_cameras=False, export_lights=False,
                          export_texcoords=False, export_attributes=False)

# ---------- cena de conferência ----------
import os
os.makedirs(CAPS, exist_ok=True)
w = bpy.data.worlds.new("Ceu"); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.62, 0.75, 0.9, 1); bg.inputs[1].default_value = 0.9
ld = bpy.data.lights.new("Sol", "SUN"); ld.energy = 4.5; ld.angle = math.radians(3)
so = bpy.data.objects.new("Sol", ld); sc.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(-35))
sol_me = bpy.data.meshes.new("Solo"); b2 = bmesh.new(); bmesh.ops.create_grid(b2, x_segments=1, y_segments=1, size=40); b2.to_mesh(sol_me); b2.free()
g._ob("Solo", sol_me, g.mat("Solo", (0.33, 0.22, 0.13), 0, 0.95), None)
try:
    sc.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError:
    sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = 32
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.render.image_settings.file_format = "PNG"
cd = bpy.data.cameras.new("Camera"); cam = bpy.data.objects.new("Camera", cd); sc.collection.objects.link(cam); sc.camera = cam
alvo = bpy.data.objects.new("Alvo", None); sc.collection.objects.link(alvo)
c = cam.constraints.new("TRACK_TO"); c.target = alvo; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
if "render" in argv:
    for nome, loc, al, lens in (("frente_34", (11.5, -9.5, 4.2), (0.3, 0, 1.4), 32),
                                ("lateral", (0.3, -17.5, 2.3), (0.3, 0, 1.6), 35),
                                ("traseira_34", (-11, 8.5, 4.5), (-1.5, 0, 1.6), 32)):
        cam.location = loc; alvo.location = al; cd.lens = lens
        sc.render.filepath = os.path.join(CAPS, nome + ".png")
        bpy.ops.render.render(write_still=True)
    print("[transbordo] renders ok")
