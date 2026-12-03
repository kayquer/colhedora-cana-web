# Exporta a colhedora para GLB com metadados para a página web.
# Uso: blender -b --factory-startup ARQUIVO.blend --python exportar_glb.py -- SAIDA.glb
#
# Contrato (lido pelo app.js em node.userData):
#   componente   : id do componente (ver COMPONENTES) no nó raiz de cada componente
#   giro_eixo    : "X" | "Y" | "Z"  (eixo LOCAL no Blender) ; giro_vel : rad/s (sinal = sentido)
#   corrente_vel : m/s  -> filhos (ordenados por nome) formam um laço fechado e andam por ele
#   oscila_eixo, oscila_amp (graus), oscila_periodo (s) -> balanço lento (giro do elevador / capuz)
import bpy, sys, re, math
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAIDA = argv[0] if argv else bpy.path.abspath("//colhedora.glb")

# ---- componentes: prefixos de nome (a ordem importa: o primeiro que casar vence) ----
COMPONENTES = [
    ("despontador",        ["Despontador"]),
    ("divisores",          ["Divisor_"]),
    ("facas_laterais",     ["Faca_Lateral"]),
    ("rolo_tombador",      ["Rolo_Tombador"]),
    ("corte_base",         ["Corte_Base"]),
    ("rolo_levantador",    ["Rolo_Levantador"]),
    ("rolos_alimentadores",["Rolo_Inferior", "Rolo_Superior", "Rolo_Transicao", "Garganta", "Trem_Rolos"]),
    ("picador",            ["Picador"]),
    ("extrator_secundario",["Extrator_Secundario"]),
    ("extrator_primario",  ["Extrator_Primario", "Camara_Limpeza"]),
    ("elevador",           ["Elevador"]),
    ("cabine",             ["Cabine"]),
    ("motor",              ["Compartimento_Motor", "Motor", "Radiador"]),
    ("tanques",            ["Tanques", "Tanque", "Bombas"]),
    ("esteiras",           ["Rodado", "Esteira"]),
    ("acesso",             ["Acesso", "Escada", "Passarela", "Corrimao"]),
    ("chassi",             ["Chassi", "Frente_Placa", "Frente_Cilindro"]),
]

def comp_de(nome):
    for cid, pref in COMPONENTES:
        if any(nome.startswith(p) for p in pref):
            return cid
    return None

raiz = bpy.data.objects.get("Colhedora_Raiz")
assert raiz, "objeto Colhedora_Raiz não encontrado"

# ---- remover o que não vai para a web (canavial, solo, câmera, luzes) ----
manter = set([raiz] + list(raiz.children_recursive))
for o in list(bpy.data.objects):
    if o not in manter:
        bpy.data.objects.remove(o)

def reparent(ob, pai):
    mw = ob.matrix_world.copy()
    ob.parent = pai
    ob.matrix_parent_inverse = Matrix.Identity(4)
    ob.matrix_world = mw

def vazio(nome, pai, mw=None):
    e = bpy.data.objects.new(nome, None)
    bpy.context.scene.collection.objects.link(e)
    e.parent = pai
    if mw is not None:
        e.matrix_world = mw
    return e

bpy.context.view_layer.update()

# ---- curvas -> malha (o glTF não exporta curva) ----
for o in list(bpy.data.objects):
    if o.type == "CURVE":
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        n = bpy.data.objects.new(o.name + "_m", me)
        bpy.context.scene.collection.objects.link(n)
        n.parent = o.parent; n.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        n.matrix_basis = o.matrix_basis.copy()
        for c in list(o.children): reparent(c, n)
        nome = o.name; bpy.data.objects.remove(o); n.name = nome
bpy.context.view_layer.update()

# ---- roscas dos divisores: pivô alinhado ao eixo do tambor (giro em Z local) ----
for tambor in [o for o in bpy.data.objects if re.match(r"Divisor_.+_Tambor$", o.name)]:
    base_nome = tambor.name[:-len("_Tambor")]
    esp = bpy.data.objects.get(base_nome + "_Espiral")
    mw = tambor.matrix_world.copy()           # o cilindro da barra tem eixo Z local
    piv = vazio(base_nome + "_Rosca", tambor.parent, mw)
    piv.matrix_world = mw
    bpy.context.view_layer.update()
    reparent(tambor, piv)
    if esp: reparent(esp, piv)
    piv["giro_eixo"] = "Z"; piv["giro_vel"] = 6.0 if ("_E" in base_nome or base_nome.endswith("E")) else -6.0

# ---- dentes da roda motriz giram com a roda ----
for roda in [o for o in bpy.data.objects if o.name.endswith("_RodaMotriz")]:
    pref = roda.name[:-len("_RodaMotriz")]
    for d in [o for o in bpy.data.objects if o.name.startswith(pref + "_DenteMotriz")]:
        reparent(d, roda)

# ---- correntes: sapatas das esteiras ----
for est in [o for o in bpy.data.objects if re.match(r"Esteira_[A-Z0-9]+$", o.name)]:
    saps = sorted([c for c in est.children if "_Sapata" in c.name and "Malha" not in c.name], key=lambda c: c.name)
    if not saps: continue
    cor = vazio(est.name + "_Corrente", est, est.matrix_world.copy())
    bpy.context.view_layer.update()
    for i, s in enumerate(saps):
        reparent(s, cor); s.name = f"{est.name}_Corrente_{i:03d}"
    cor["corrente_vel"] = 1.2

# ---- corrente do elevador: talisca + 2 elos viram um elo só; laço = ida (sobe) + volta (desce) ----
el = bpy.data.objects.get("Elevador")
if el:
    tal = [o for o in el.children if o.name.startswith("Elevador_Talisca_")]
    ida = sorted([o for o in tal if "_Ida" in o.name], key=lambda o: o.name)
    volta = sorted([o for o in tal if "_Volta" in o.name], key=lambda o: o.name, reverse=True)
    cor = vazio("Elevador_Corrente", el, el.matrix_world.copy())
    bpy.context.view_layer.update()
    for i, t in enumerate(ida + volta):
        tag = t.name.split("_")[-1]  # Ida01 / Volta01
        elos = [o for o in el.children if o.name.startswith("Elevador_Elo_" + tag)]
        if elos:
            for o in (t, *elos): o.select_set(False)
            # junta (cada elo vira cópia de malha própria)
            t.data = t.data.copy()
            for e in elos: e.data = e.data.copy()
            ctx = {"active_object": t, "selected_editable_objects": [t, *elos], "object": t}
            with bpy.context.temp_override(**ctx):
                bpy.ops.object.join()
        reparent(t, cor); t.name = f"Elevador_Corrente_{i:03d}"
    cor["corrente_vel"] = 1.6

# ---- giros (eixo local no Blender) ----
REGRAS = [  # (regex, eixo, vel rad/s)
    (r"^Rolo_Tombador$", "Y", 5.0),
    (r"^Rolo_Levantador$", "Y", -7.0),
    (r"^Rolo_Inferior_.*\d$", "Y", -7.0),
    (r"^Rolo_Superior_.*\d$", "Y", 7.0),
    (r"^Rolo_Transicao.*$", "Y", -7.0),
    (r"^Picador_Tambor_Superior.*$", "Y", 14.0),
    (r"^Picador_Tambor_Inferior.*$", "Y", -14.0),
    (r"^Corte_Base_Disco_.*E\d*$", "Z", 9.0),
    (r"^Corte_Base_Disco_.*D\d*$", "Z", -9.0),
    (r"^Faca_Lateral_[A-Z0-9]+$", "Z", 8.0),
    (r"^Extrator_Primario_Ventilador$", "Z", 12.0),
    (r"^Extrator_Secundario_Ventilador$", "Z", 14.0),
    (r"^Radiador_Ventilador_Reversivel$", "Z", 10.0),
    (r"^Despontador_Tambor_.*E$", "Z", 6.0),
    (r"^Despontador_Tambor_.*D$", "Z", -6.0),
    (r"^Despontador_DiscoCorte$", "Z", 12.0),
    (r"^Esteira_.+_(RodaMotriz|RodaGuia|Rolete\d+|RoleteSup)$", "Z", 3.3),
    (r"^Elevador_RodaCorrente.*$", "Z", 7.0),
    (r"^Elevador_Eixo.*$", "Z", 7.0),
]
for o in bpy.data.objects:
    for rx, eixo, vel in REGRAS:
        if re.match(rx, o.name):
            o["giro_eixo"] = eixo; o["giro_vel"] = vel
            break

for nome, amp, per in (("Elevador_Giro", 25.0, 9.0), ("Extrator_Primario_Capuz", 35.0, 7.0)):
    o = bpy.data.objects.get(nome)
    if o: o["oscila_eixo"] = "Z"; o["oscila_amp"] = amp; o["oscila_periodo"] = per

# ---- grupos por componente: C_<id> sob a raiz; peças aninhadas em outro componente só ganham a marca ----
bpy.context.view_layer.update()
grupos = {}
def ancestral_comp(o):
    p = o.parent
    while p is not None and p != raiz:
        c = p.get("componente") or comp_de(p.name)
        if c: return c
        p = p.parent
    return None

objs = sorted([o for o in raiz.children_recursive], key=lambda o: len(o.children_recursive), reverse=True)
for o in list(raiz.children_recursive):
    if o.name.startswith("C_"): continue
    cid = comp_de(o.name)
    if not cid: continue
    anc = ancestral_comp(o)
    if anc == cid: continue          # já está dentro do próprio componente
    if anc is not None:              # dentro de outro componente (ex.: extrator secundário no elevador)
        o["componente"] = cid; continue
    if cid not in grupos:
        grupos[cid] = vazio("C_" + cid, raiz, Matrix.Identity(4))
        grupos[cid]["componente"] = cid
    bpy.context.view_layer.update()
    reparent(o, grupos[cid])

# empties de grupo sem filhos (ex.: Frente_Colheita esvaziado) continuam, sem problema
sem = [o.name for o in raiz.children if not o.name.startswith("C_")]
print("[export] componentes:", sorted(grupos), "| fora de grupo:", sem)

bpy.ops.export_scene.gltf(
    filepath=SAIDA, export_format="GLB", export_extras=True, export_apply=True,
    export_yup=True, export_cameras=False, export_lights=False, use_visible=False,
)
print("[export] ok", SAIDA)
