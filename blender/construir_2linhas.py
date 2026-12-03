# Colhedora de cana genérica de 2 LINHAS (headless).
# Uso: blender -b --factory-startup --python construir_2linhas.py
# Frente = +X, esquerda = +Y, Z para cima. Origem = centro do eixo de tração, no solo.
# Linhas de cana em y = ±0,75 m (espaçamento 1,5 m); bitola 3,0 m (esteiras em y = ±1,5 m).
import bpy, bmesh, math, os
from mathutils import Vector

HELPERS = r"C:\Users\kayqu\OneDrive\Documents\blender\colhedora_cana\colhedora_helpers.py"
SAIDA = r"C:\Users\kayqu\OneDrive\Documents\blender\colhedora_cana\colhedora_cana_2linhas.blend"

bpy.ops.wm.read_homefile(use_empty=True)
txt = bpy.data.texts.new("colhedora_helpers")
txt.from_string(open(HELPERS, encoding="utf-8").read())
txt.use_fake_user = True
ns = {}
exec(txt.as_string(), ns)
g = type("G", (), ns)

sc = bpy.context.scene
sc.view_settings.view_transform = "Standard"

# ---------------- materiais (os mesmos da versão de 1 linha) ----------------
g.mat("Pintura_Carroceria", (0.78, 0.46, 0.10), 0.2, 0.35)
g.mat("Chassi_Grafite", (0.06, 0.065, 0.07), 0.4, 0.5)
g.mat("Aco_Usinado", (0.55, 0.56, 0.58), 1.0, 0.3)
g.mat("Aco_Desgaste", (0.32, 0.30, 0.28), 0.9, 0.55)
g.mat("Borracha", (0.02, 0.02, 0.02), 0, 0.85)
g.mat("Vidro", (0.12, 0.18, 0.2), 0, 0.05)
g.mat("Amarelo_Seguranca", (0.95, 0.75, 0.05), 0, 0.4)
g.mat("Tela_Radiador", (0.1, 0.1, 0.1), 0.8, 0.6)
g.mat("Farol", (1, 1, 0.95), 0, 0.1, emis=(1, 0.97, 0.9))
g.mat("Giroflex", (1, 0.45, 0.0), 0, 0.2, emis=(1, 0.4, 0))
P = g.M("Pintura_Carroceria"); C = g.M("Chassi_Grafite"); A = g.M("Aco_Usinado"); D = g.M("Aco_Desgaste")
Bo = g.M("Borracha"); V = g.M("Vidro"); Y = g.M("Amarelo_Seguranca"); Tr = g.M("Tela_Radiador")
F = g.M("Farol"); Gf = g.M("Giroflex")

LINHAS = {"A": 0.75, "B": -0.75}   # A = linha da esquerda (+Y), B = da direita
BIT = 1.5                          # meia bitola

raiz = g.vazio("Colhedora_Raiz")

# ================= 1. rodado e chassi =================
rod = g.vazio("Rodado", pai=raiz)
for lado, y in (("E", BIT), ("D", -BIT)):
    g.esteira("Esteira_" + lado, y, -1.15 + 0.36, 2.35, 0.36, 0.32, 0.559, Bo, D, C, pai=rod)
ch = g.vazio("Chassi", pai=raiz)
g.caixa("Chassi_Longarina_E", (4.4, 0.18, 0.34), (0.75, 0.62, 0.8), C, ch, chanfro=0.015)
g.caixa("Chassi_Longarina_D", (4.4, 0.18, 0.34), (0.75, -0.62, 0.8), C, ch, chanfro=0.015)
for i, x in enumerate((-0.9, 0.3, 1.5, 2.6)):
    g.caixa(f"Chassi_Travessa{i+1}", (0.2, 3.0, 0.22), (x, 0, 0.8), C, ch, chanfro=0.01)
for lado, y in (("E", BIT), ("D", -BIT)):
    for x in (-0.2, 1.6):
        g.caixa(f"Chassi_Suporte_{lado}{x}", (0.3, 0.3, 0.25), (x, y, 0.64), C, ch)

# ================= 2. frente de colheita =================
fr = g.vazio("Frente_Colheita", pai=raiz)
# placas laterais da estrutura da frente (fora das duas linhas) + placa central
for nome, yy in (("E", 1.22), ("D", -1.22), ("C", 0.0)):
    g.perfil_extrudado(f"Frente_PlacaLateral_{nome}",
                       [(2.45, 0.25), (3.75, 0.12), (3.95, 0.55), (3.4, 1.75), (2.45, 1.75)],
                       0.05, C, fr, loc=(0, yy, 0))
# três divisores: dois laterais e um central
for lado, yv, fase in (("E", 1.45, 0.0), ("C", 0.0, math.pi / 2), ("D", -1.45, math.pi)):
    dv = g.vazio(f"Divisor_Linha_{lado}", (0, yv, 0), fr)
    base = (4.75, 0, 0.18); topo = (3.85, 0, 1.85)
    g.barra(f"Divisor_{lado}_Tambor", base, topo, 0.10, D, dv)
    g.helice_conica(f"Divisor_{lado}_Espiral", base, topo, 0.24, 0.13, 4.5, 0.028, A, dv, fase=fase)
    g.cilindro(f"Divisor_{lado}_MotorHidr", 0.09, 0.22, (3.8, 0, 1.95), C, dv)
    g.perfil_extrudado(f"Divisor_{lado}_Sapata", [(5.10, 0.02), (4.85, 0.0), (4.2, 0.0), (4.2, 0.18), (4.75, 0.12)], 0.16, D, dv)
    g.perfil_extrudado(f"Divisor_{lado}_Ponteira", [(5.10, 0.02), (5.0, 0.10), (4.6, 0.18), (4.75, 0.05)], 0.10, Y, dv)
    g.barra(f"Divisor_{lado}_CilindroFlutuacao", (3.4, 0, 1.6), (4.1, 0, 0.95), 0.045, A, dv)
    if lado != "C":   # bandeja do lado de fora
        s = 1 if lado == "E" else -1
        g.perfil_extrudado(f"Divisor_{lado}_Bandeja", [(4.6, 0.12), (3.7, 0.1), (3.7, 0.9), (4.1, 0.9)], 0.04, P, dv, loc=(0, s * 0.18, 0))
    # facas laterais: cortam a palha entre linhas (lado voltado para cada linha)
    for k, dy in enumerate((-0.22, 0.22)):
        if (lado == "E" and dy > 0) or (lado == "D" and dy < 0):
            continue
        suf = lado if lado != "C" else ("CE" if dy > 0 else "CD")
        g.disco_facas(f"Faca_Lateral_{suf}", 0.26, 8, (4.15, dy, 0.42), (math.pi / 2, 0, 0), D, A, dv, comp_faca=0.07)
# rolo tombador e rolo levantador largos (atendem as duas linhas)
g.rolo_aletado("Rolo_Tombador", 0.16, 2.6, 6, (4.3, 0, 0.78), D, A, fr)
for s in (1, -1):
    g.barra(f"Rolo_Tombador_Braco{'E' if s > 0 else 'D'}", (3.5, s * 1.25, 1.3), (4.3, s * 1.25, 0.78), 0.05, C, fr)
g.rolo_aletado("Rolo_Levantador", 0.15, 2.4, 8, (2.95, 0, 0.36), D, A, fr)
# dois conjuntos de corte de base (um por linha), 2 discos de 5 facas cada (diâm. ~0,58 m)
cb = g.vazio("Corte_Base", pai=fr)
for L, yl in LINHAS.items():
    for lado, s in (("E", 1), ("D", -1)):
        y = yl + s * 0.30
        g.disco_facas(f"Corte_Base_Disco_{L}_{lado}", 0.29, 5, (3.45, y, 0.07), (0, math.radians(-9), 0), A, D, cb, esp=0.03, comp_faca=0.13)
        g.cilindro(f"Corte_Base_Eixo_{L}_{lado}", 0.07, 0.45, (3.42, y, 0.32), A, cb)
        g.cilindro(f"Corte_Base_MotorHidr_{L}_{lado}", 0.1, 0.25, (3.4, y, 0.62), C, cb)
    g.caixa(f"Corte_Base_CaixaEngrenagens_{L}", (0.42, 0.95, 0.2), (3.38, yl, 0.55), C, cb, chanfro=0.03)
    g.caixa(f"Corte_Base_Guarda_{L}", (0.12, 1.0, 0.3), (3.75, yl, 0.25), D, cb, chanfro=0.02)
for s in (1, -1):
    g.barra(f"Frente_CilindroLevante_{'E' if s > 0 else 'D'}", (1.9, s * 0.9, 0.9), (3.1, s * 0.9, 1.6), 0.06, A, fr)

# ================= 3. rolos alimentadores (2 conjuntos frontais + 1 traseiro comum) =================
tr = g.vazio("Trem_Rolos_Alimentadores", pai=raiz)
p0 = Vector((2.65, 0.48)); p1 = Vector((1.30, 1.10))   # 1º e 4º rolo inferior (x, z)
d = (p1 - p0).normalized(); nrm = Vector((-d.y, d.x))
if nrm.y < 0: nrm = -nrm
for L, yl in LINHAS.items():
    for i in range(4):
        p = p0.lerp(p1, i / 3)
        g.rolo_aletado(f"Rolo_Inferior_{L}{i+1}", 0.12, 0.9, 6, (p.x, yl, p.y), D, A, tr)
        q = p + nrm * 0.36 + d * 0.08
        g.rolo_aletado(f"Rolo_Superior_{L}{i+1}", 0.12, 0.9, 6, (q.x, yl, q.y), D, A, tr)
        for s in (1, -1):
            sl = 'E' if s > 0 else 'D'
            g.barra(f"Rolo_Superior_{L}{i+1}_Braco{sl}", (q.x, yl + s * 0.5, q.y), (q.x - 0.3, yl + s * 0.5, q.y + 0.22), 0.03, C, tr)
            g.caixa(f"Rolo_Superior_{L}{i+1}_Batente{sl}", (0.08, 0.06, 0.06), (q.x - 0.3, yl + s * 0.5, q.y + 0.3), Bo, tr)
            g.cilindro(f"Rolo_Inferior_{L}{i+1}_Mancal{sl}", 0.08, 0.1, (p.x, yl + s * 0.5, p.y), C, tr, rot=(math.pi / 2, 0, 0), seg=16)
    # paredes da garganta de cada linha
    pts = [(2.9, 0.15), (3.05, 0.85), (1.35, 1.75), (1.05, 1.65), (1.05, 0.95)]
    for s in (1, -1):
        g.perfil_extrudado(f"Garganta_Parede_{L}{'E' if s > 0 else 'D'}", pts, 0.04, P, tr, loc=(0, yl + s * 0.54, 0))
    ang = math.atan2(1.75 - 0.85, 1.35 - 3.05)
    g.caixa(f"Garganta_Tampa_{L}", (1.95, 1.12, 0.04), ((3.05 + 1.35) / 2, yl, (0.85 + 1.75) / 2 + 0.04), P, tr, rot=(0, -ang + math.pi, 0))
# rolo de transição comum: junta as duas linhas antes do picador
pt = p1 + d * 0.42
g.rolo_aletado("Rolo_Transicao", 0.13, 1.7, 6, (pt.x - 0.15, 0, pt.y + 0.05), D, A, tr)
g.rolo_aletado("Rolo_Superior_T1", 0.13, 1.7, 6, (pt.x - 0.15 + nrm.x * 0.38, 0, pt.y + 0.05 + nrm.y * 0.38), D, A, tr)
# funil que converge as duas gargantas para o picador
for s in (1, -1):
    g.perfil_extrudado(f"Garganta_Funil_{'E' if s > 0 else 'D'}", [(1.35, 0.95), (1.35, 1.8), (0.6, 2.0), (0.6, 1.0)], 0.04, P, tr, loc=(0, s * 0.92, 0))

# ================= 4. picador largo (2 tambores, 5 facões por tambor = 10 facões de 95 mm) =================
pc = g.vazio("Picador", pai=raiz)
for nome, (x, z), sent in (("Superior", (0.32, 1.72), 1), ("Inferior", (0.38, 1.30), -1)):
    e = g.vazio(f"Picador_Tambor_{nome}", (x, 0, z), pc)
    g.cilindro(f"Picador_{nome}_Tambor", 0.19, 1.7, (0, 0, 0), A, e, rot=(math.pi / 2, 0, 0), seg=32)
    for k in range(5):
        a = 2 * math.pi * k / 5 + (0.4 if sent > 0 else 0)
        g.caixa(f"Picador_{nome}_Faca{k+1}", (0.2, 1.66, 0.012), (0.21 * math.cos(a), 0, 0.21 * math.sin(a)), D, e, rot=(0, -a - 1.2, 0))
    g.cilindro(f"Picador_{nome}_MotorHidr", 0.11, 0.2, (0, -1.0, 0), C, e, rot=(math.pi / 2, 0, 0), seg=20)
g.caixa("Picador_Carcaca", (0.75, 1.9, 0.95), (0.32, 0, 1.52), C, pc, chanfro=0.04)
g.caixa("Picador_Defletor", (0.55, 1.7, 0.03), (-0.1, 0, 2.0), D, pc, rot=(0, math.radians(-18), 0))

# ================= 5. câmara de limpeza + extrator primário (4 pás, diâm. 1,524 m) =================
ex = g.vazio("Extrator_Primario", pai=raiz)
g.caixa("Camara_Limpeza", (1.9, 1.9, 1.45), (-0.95, 0, 1.78), P, ex, chanfro=0.05)
g.cilindro("Extrator_Primario_Carcaca", 0.86, 0.7, (-1.05, 0, 2.82), P, ex, seg=48)
g.cilindro("Extrator_Primario_Anel", 0.9, 0.08, (-1.05, 0, 3.15), C, ex, seg=48)
g.cilindro("Extrator_Primario_Base", 0.92, 0.12, (-1.05, 0, 2.48), C, ex, seg=48)
g.ventilador("Extrator_Primario_Ventilador", 0.762, 4, (-1.05, 0, 2.9), (0, 0, 0), A, C, ex, passo=0.5)
cap = g.vazio("Extrator_Primario_Capuz", (-1.05, 0, 3.19), ex)
Rarc = 0.6; segs = 12; ring = 28
me = bpy.data.meshes.new("Capuz"); bm = bmesh.new(); rings = []
for i in range(segs + 1):
    t = i / segs; a = t * math.radians(100)
    R = 0.84 - 0.3 * t
    c = Vector((-Rarc * (1 - math.cos(a)), 0, Rarc * math.sin(a)))
    tang = Vector((-math.sin(a), 0, math.cos(a))); side = Vector((0, 1, 0)); up = tang.cross(side).normalized()
    rings.append([bm.verts.new(c + side * R * math.cos(2 * math.pi * j / ring) + up * R * 0.8 * math.sin(2 * math.pi * j / ring)) for j in range(ring)])
for i in range(segs):
    for j in range(ring):
        bm.faces.new((rings[i][j], rings[i][(j + 1) % ring], rings[i + 1][(j + 1) % ring], rings[i + 1][j]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
co = g._ob("Extrator_Primario_Capuz_Duto", me, P, cap)
s_ = co.modifiers.new("Espessura", "SOLIDIFY"); s_.thickness = 0.025
g.cilindro("Extrator_Primario_Coroa_Giro", 0.88, 0.1, (0, 0, 0), A, cap, seg=48)
a = math.radians(100); boca = Vector((-Rarc * (1 - math.cos(a)), 0, Rarc * math.sin(a)))
for k in range(5):
    g.caixa(f"Extrator_Primario_Cortina{k+1}", (0.012, 0.19, 0.45), (boca.x - 0.02, -0.4 + 0.2 * k, boca.z - 0.45), Bo, cap)
g.cilindro("Extrator_Primario_Capuz_MotorGiro", 0.1, 0.2, (0.55, -0.6, 0.15), C, cap)

# ================= 6. cabine (alargada) =================
cb = g.vazio("Cabine", (2.0, 0.35, 2.0), raiz)
CW = 2.1   # largura da cabine
hw = CW / 2
g.caixa("Cabine_Piso", (1.9, CW, 0.12), (0, 0, 0.06), C, cb, chanfro=0.02)
g.caixa("Cabine_Teto", (1.95, CW + 0.05, 0.14), (0, 0, 1.98), P, cb, chanfro=0.05)
g.caixa("Cabine_TetoPainel", (1.7, CW - 0.2, 0.08), (0, 0, 2.08), P, cb, chanfro=0.03)
for i, (x, y) in enumerate(((0.9, hw - 0.05), (0.9, -hw + 0.05), (-0.9, hw - 0.05), (-0.9, -hw + 0.05))):
    g.caixa(f"Cabine_Coluna{i+1}", (0.07, 0.07, 1.85), (x, y, 1.0), C, cb)
g.caixa("Cabine_ParaBrisa", (0.02, CW - 0.14, 1.78), (0.95, 0, 1.02), V, cb, rot=(0, math.radians(-6), 0))
for s in (1, -1):
    sl = 'E' if s > 0 else 'D'
    g.caixa(f"Cabine_VidroLateral_{sl}", (1.72, 0.02, 1.4), (0, s * (hw - 0.02), 1.2), V, cb)
    g.caixa(f"Cabine_Retrovisor_{sl}", (0.05, 0.25, 0.38), (1.0, s * (hw + 0.5), 1.6), C, cb, chanfro=0.02)
    g.barra(f"Cabine_BracoRetrovisor_{sl}", (0.95, s * (hw + 0.02), 1.8), (1.0, s * (hw + 0.42), 1.6), 0.02, C, cb)
g.caixa("Cabine_VidroTraseiro", (0.02, CW - 0.14, 1.2), (-0.93, 0, 1.3), V, cb)
g.caixa("Cabine_Porta_Moldura", (0.9, 0.03, 1.7), (0.1, hw - 0.01, 0.98), C, cb)
g.barra("Cabine_Puxador", (0.4, hw + 0.02, 1.0), (0.4, hw + 0.02, 1.25), 0.015, A, cb)
g.barra("Cabine_Limpador", (0.98, -0.3, 0.35), (0.98, 0.25, 1.1), 0.012, C, cb)
g.caixa("Cabine_ProtetorParaBrisa", (0.05, CW + 0.05, 0.06), (1.12, 0, 0.25), C, cb)
for k, y in enumerate((-0.85, -0.3, 0.3, 0.85)):
    g.caixa(f"Cabine_FarolTrab{k+1}", (0.08, 0.22, 0.12), (0.98, y, 2.08), F, cb, chanfro=0.01)
for k, y in enumerate((-0.7, 0.7)):
    g.caixa(f"Cabine_FarolTraseiro{k+1}", (0.08, 0.2, 0.12), (-0.98, y, 2.08), F, cb, chanfro=0.01)
g.cilindro("Cabine_Giroflex", 0.08, 0.14, (-0.6, 0.7, 2.2), Gf, cb, seg=16)
g.caixa("Cabine_ArCondicionado", (0.7, 0.9, 0.22), (-0.45, 0, 2.23), C, cb, chanfro=0.04)
g.cilindro("Cabine_Antena", 0.008, 0.24, (-0.8, -0.8, 2.35), C, cb, seg=6)   # antena encurtada
g.caixa("Cabine_Camera_Frontal", (0.08, 0.1, 0.08), (1.0, 0, 2.18), C, cb)
g.caixa("Cabine_Banco", (0.5, 0.55, 0.12), (-0.2, 0, 0.6), Bo, cb, chanfro=0.03)
g.caixa("Cabine_BancoEncosto", (0.12, 0.55, 0.65), (-0.45, 0, 0.95), Bo, cb, chanfro=0.03)
g.caixa("Cabine_Console", (0.5, 0.18, 0.55), (-0.1, -0.38, 0.6), C, cb)
g.cilindro("Cabine_Joystick", 0.03, 0.18, (0.05, -0.38, 0.95), Bo, cb, seg=10)
g.caixa("Cabine_Monitor", (0.04, 0.28, 0.2), (0.5, -0.5, 1.3), C, cb, rot=(0, math.radians(-20), 0))
g.barra("Cabine_ColunaDirecao", (0.65, 0, 0.2), (0.4, 0, 0.95), 0.035, C, cb)
g.cilindro("Cabine_Volante", 0.2, 0.04, (0.38, 0, 0.98), Bo, cb, rot=(0, math.radians(-60), 0), seg=24)

# ================= 7. motor maior, radiador, tanques, acesso =================
mt = g.vazio("Compartimento_Motor", (0.5, 0, 2.72), raiz)
g.caixa("Motor_Capo", (1.25, 3.0, 1.35), (0, 0, 0), P, mt, chanfro=0.06)
g.caixa("Motor_Bloco_6cil", (0.9, 1.7, 0.7), (0, 0, -0.15), C, mt)
for k in range(6):
    g.cilindro(f"Motor_Tampa_Cil{k+1}", 0.065, 0.06, (0, -0.68 + 0.27 * k, 0.22), A, mt, seg=12)
g.caixa("Radiador_Pacote", (1.05, 0.35, 1.1), (0, 1.67, 0), C, mt)
g.caixa("Radiador_Tela", (1.0, 0.02, 1.05), (0, 1.85, 0), Tr, mt)
for k in range(11):
    g.caixa(f"Radiador_Aleta{k+1}", (1.0, 0.015, 0.02), (0, 1.87, -0.48 + 0.095 * k), C, mt)
g.ventilador("Radiador_Ventilador_Reversivel", 0.46, 8, (0, 1.57, 0), (math.pi / 2, 0, 0), A, C, mt, passo=0.4)
g.cilindro("Motor_Escapamento", 0.08, 1.0, (-0.45, -1.15, 1.15), A, mt, seg=16)
g.cilindro("Motor_Escapamento_Abafador", 0.18, 0.5, (-0.45, -1.15, 0.72), A, mt, seg=20)
g.cilindro("Motor_FiltroAr", 0.22, 0.6, (0.45, -1.15, 0.9), C, mt, seg=20)
g.cilindro("Motor_PreFiltro", 0.13, 0.2, (0.45, -1.15, 1.28), Bo, mt, seg=16)
tq = g.vazio("Tanques", pai=raiz)
g.caixa("Tanque_Combustivel", (1.6, 0.42, 0.95), (-1.0, -1.72, 1.55), P, tq, chanfro=0.06)
g.cilindro("Tanque_Combustivel_Bocal", 0.06, 0.08, (-0.5, -1.72, 2.06), C, tq, seg=12)
g.caixa("Tanque_Oleo_Hidraulico", (1.4, 0.42, 0.9), (-1.0, 1.72, 1.55), P, tq, chanfro=0.06)
g.cilindro("Tanque_Hidraulico_Visor", 0.04, 0.02, (-1.0, 1.935, 1.6), V, tq, rot=(math.pi / 2, 0, 0), seg=12)
g.caixa("Bombas_Hidraulicas", (0.5, 0.9, 0.4), (0.0, 0, 1.0), C, tq)
ac = g.vazio("Acesso", pai=raiz)
YA = 1.95   # escada do lado esquerdo, por fora da esteira
for k in range(6):
    g.caixa(f"Escada_Degrau{k+1}", (0.32, 0.5, 0.04), (2.95 - 0.05 * k, YA, 0.5 + 0.3 * k), C, ac)
for x in (3.12, 2.7):
    g.barra(f"Escada_Lateral{x}", (x, YA + 0.25, 0.35), (x - 0.25, YA + 0.25, 2.0), 0.03, Y, ac)
    g.barra(f"Escada_LateralInt{x}", (x, YA - 0.25, 0.35), (x - 0.25, YA - 0.25, 2.0), 0.03, Y, ac)
g.caixa("Passarela_Topo", (2.2, 0.45, 0.05), (1.6, YA, 1.98), C, ac)
g.corrimao("Corrimao_Passarela", [(2.8, YA + 0.2, 2.0), (2.8, YA + 0.2, 3.0), (0.6, YA + 0.2, 3.0), (0.5, YA + 0.2, 2.0)], Y, ac)
g.corrimao("Corrimao_Escada", [(3.15, YA + 0.25, 0.6), (3.15, YA + 0.25, 1.6), (2.85, YA + 0.25, 3.0)], Y, ac)

# ================= 8. elevador (giro de 170°) + extrator secundário (3 pás, diâm. 1,22 m) =================
base = Vector((-2.05, 0, 0.95)); tip = Vector((-8.45, 0, 5.05))
L = (base - tip).length; th = math.atan2(tip.z - base.z, -(tip.x - base.x))
gi = g.vazio("Elevador_Giro", tuple(base), raiz); gi.rotation_euler = (0, 0, math.pi)
g.cilindro("Elevador_CoroaGiro", 0.62, 0.14, (0, 0, -0.12), A, gi, seg=48)
g.cilindro("Elevador_MesaGiro", 0.7, 0.1, (0, 0, -0.24), C, gi, seg=48)
g.cilindro("Elevador_MotorGiro", 0.1, 0.22, (0.4, 0.6, -0.1), C, gi, seg=16)
el = g.vazio("Elevador", (0, 0, 0.05), gi); el.rotation_euler = (0, -th, 0)
W = 1.0
g.caixa("Elevador_Piso", (L, W + 0.1, 0.04), (L / 2, 0, 0), D, el)
for s in (1, -1):
    sl = 'E' if s > 0 else 'D'
    g.caixa(f"Elevador_Parede_{sl}", (L, 0.04, 0.62), (L / 2, s * (W / 2 + 0.06), 0.18), P, el, chanfro=0.01)
    g.caixa(f"Elevador_Viga_{sl}", (L, 0.12, 0.1), (L / 2, s * (W / 2 + 0.1), -0.18), C, el)
    for k in range(9):
        g.caixa(f"Elevador_Reforco_{sl}{k+1}", (0.06, 0.05, 0.62), (0.5 + k * (L - 1) / 8, s * (W / 2 + 0.09), 0.18), C, el)
me = bpy.data.meshes.new("Talisca"); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
bmesh.ops.scale(bm, vec=(0.025, W - 0.04, 0.16), verts=bm.verts); bm.to_mesh(me); bm.free(); me.materials.append(D)
mc = bpy.data.meshes.new("Elo"); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
bmesh.ops.scale(bm, vec=(0.17, 0.03, 0.05), verts=bm.verts); bm.to_mesh(mc); bm.free(); mc.materials.append(A)
passo = 0.34; n = int((L - 0.5) / passo)
for k in range(n):
    x = 0.25 + k * passo
    for z, inv, tag in ((0.1, 1, "Ida"), (-0.34, -1, "Volta")):
        t = bpy.data.objects.new(f"Elevador_Talisca_{tag}{k+1:02d}", me); g.link(t); t.parent = el; t.location = (x, 0, z + inv * 0.08)
        for s in (1, -1):
            e = bpy.data.objects.new(f"Elevador_Elo_{tag}{k+1:02d}{'E' if s > 0 else 'D'}", mc); g.link(e); e.parent = el; e.location = (x, s * (W / 2 - 0.03), z)
for nome, x in (("Inferior", 0.1), ("Superior", L - 0.05)):
    g.cilindro(f"Elevador_Eixo{nome}", 0.05, W + 0.3, (x, 0, -0.12), A, el, rot=(math.pi / 2, 0, 0), seg=16)
    for s in (1, -1):
        g.cilindro(f"Elevador_RodaCorrente{nome}_{'E' if s > 0 else 'D'}", 0.23, 0.05, (x, s * (W / 2 - 0.03), -0.12), A, el, rot=(math.pi / 2, 0, 0), seg=20)
g.cilindro("Elevador_MotorCorrente", 0.11, 0.22, (L - 0.05, -(W / 2 + 0.25), -0.12), C, el, rot=(math.pi / 2, 0, 0), seg=16)
g.caixa("Elevador_AbaDescarga", (0.6, W + 0.08, 0.03), (L + 0.25, 0, -0.32), P, el, rot=(0, math.radians(55), 0))
g.barra("Elevador_CilindroAba", (L - 0.4, W / 2 + 0.15, 0.1), (L + 0.15, W / 2 + 0.15, -0.25), 0.025, A, el)
ex2 = g.vazio("Extrator_Secundario", (L - 0.45, 0, 0.45), el); ex2.rotation_euler = (0, th, 0)
g.cilindro("Extrator_Secundario_Carcaca", 0.66, 0.55, (0, 0, 0.3), P, ex2, seg=40)
g.ventilador("Extrator_Secundario_Ventilador", 0.61, 3, (0, 0, 0.35), (0, 0, 0), A, C, ex2, passo=0.55)
g.cilindro("Extrator_Secundario_Capuz", 0.68, 0.38, (0, 0, 0.78), P, ex2, seg=40, r2=0.45)
g.cilindro("Extrator_Secundario_Saida", 0.45, 0.05, (0, 0, 0.99), C, ex2, seg=40)
g.cilindro("Extrator_Secundario_Motor", 0.1, 0.24, (0, 0, 1.12), C, ex2, seg=16)
for k, s in enumerate((1, -1)):
    g.caixa(f"Elevador_Farol{k+1}", (0.1, 0.16, 0.12), (L - 0.9, s * (W / 2 + 0.2), 0.55), F, el, chanfro=0.01)
for s in (1, -1):
    sl = 'E' if s > 0 else 'D'
    g.barra(f"Elevador_CilindroLevante_{sl}_Camisa", (0.25, s * 0.66, -0.2), (1.6, s * 0.66, -0.75), 0.07, C, el)
    g.barra(f"Elevador_CilindroLevante_{sl}_Haste", (1.6, s * 0.66, -0.75), (2.6, s * 0.66, -0.25), 0.04, A, el)

# ================= 9. despontador largo (cobre as duas linhas) =================
dp = g.vazio("Despontador", pai=raiz)
for s in (1, -1):
    sl = 'E' if s > 0 else 'D'
    g.barra(f"Despontador_BracoSup_{sl}", (3.0, s * 0.45, 3.55), (4.35, s * 0.45, 3.0), 0.06, C, dp)
    g.barra(f"Despontador_BracoInf_{sl}", (3.0, s * 0.45, 3.1), (4.35, s * 0.45, 2.6), 0.06, C, dp)
g.barra("Despontador_CilindroAltura", (3.0, 0, 2.9), (4.0, 0, 3.25), 0.05, A, dp)
g.caixa("Despontador_Suporte", (0.2, 1.1, 0.6), (2.98, 0, 3.3), C, dp, chanfro=0.02)
cabd = g.vazio("Despontador_Cabeca", (4.45, 0, 2.75), dp)
g.caixa("Despontador_Quadro", (0.5, 2.5, 0.12), (0, 0, 0.32), P, cabd, chanfro=0.02)
for L_, yl in LINHAS.items():
    for s in (1, -1):
        sl = 'E' if s > 0 else 'D'
        nome = f"Despontador_Tambor_{L_}{sl}"
        e = g.vazio(nome, (0.05, yl + s * 0.32, 0), cabd)
        g.cilindro(nome + "_Corpo", 0.1, 0.55, (0, 0, 0), D, e, seg=16)
        for k in range(6):
            a = 2 * math.pi * k / 6
            g.caixa(f"{nome}_Aleta{k+1}", (0.12, 0.015, 0.5), (0.13 * math.cos(a), 0.13 * math.sin(a), 0), A, e, rot=(0, 0, a))
        g.cilindro(nome + "_Motor", 0.08, 0.16, (0, 0, 0.42), C, e, seg=12)
g.disco_facas("Despontador_DiscoCorte", 0.5, 8, (0.05, 0, -0.32), (0, 0, 0), A, D, cabd, esp=0.02, comp_faca=0.14)
g.caixa("Despontador_Defletor_Descarga", (0.4, 0.03, 0.4), (-0.05, -1.32, -0.15), P, cabd, rot=(0, 0, math.radians(25)))

bpy.context.view_layer.update()
# ---------------- conferência de medidas ----------------
pts = [o.matrix_world @ Vector(c) for o in bpy.data.objects if o.type in {"MESH", "CURVE"} for c in o.bound_box]
xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
print(f"[2linhas] comprimento {max(xs)-min(xs):.2f} m (x {min(xs):.2f} a {max(xs):.2f}) | largura {max(ys)-min(ys):.2f} m | altura {max(zs):.2f} m")
dg = bpy.context.evaluated_depsgraph_get(); tris = 0; npc = 0
for o in bpy.data.objects:
    if o.type in {"MESH", "CURVE"}:
        e = o.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles(); tris += len(m.loop_triangles); e.to_mesh_clear(); npc += 1
print(f"[2linhas] {npc} peças, {tris} triângulos, {len(bpy.data.objects)} objetos")
os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
print("[2linhas] salvo", SAIDA)
