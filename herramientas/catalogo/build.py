"""Monta public/vista-previa/catalogo.js y copia las fotos a public/vista-previa/img/.
Precio de venta = exactamente el doble del precio por unidad del proveedor, en cada tramo.
En la salida NO va el precio de compra ni ninguna dirección del proveedor."""
import json, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
from grupos import agrupar, ficha_de
from ficha import leer_ficha

DATA = "/home/claude/data"
WEB = "/home/claude/nuevoimpacto/public/vista-previa"
IMG_OUT = f"{WEB}/img"
os.makedirs(IMG_OUT, exist_ok=True)

MINIMO = 5
COLORES = json.load(open(os.path.join(os.path.dirname(__file__), "colores.json")))

def foto(ref):
    return "".join(c if c.isalnum() or c in "-_" else "_" for c in ref) + ".webp"

def bonito(t):
    t = re.sub(r"\s+", " ", t).strip()
    if t.upper() != t: return t
    t = t.lower()
    t = re.sub(r'"([^"]+)"', lambda m: '"' + m.group(1).title() + '"', t)
    return t[:1].upper() + t[1:]

def stock(txt):
    t = txt.replace(" ", "").replace(".", "").replace("uds", "")
    if t.startswith("+") and t[1:].isdigit(): return "+" + t[1:]
    return int(t) if t.isdigit() else 0

ART = [("llaver", "llavero"), ("bolíg", "boli"), ("escritura", "boli"), ("taza", "taza"), ("botell", "botella"),
       ("termo", "botella"), ("bolsa", "bolsa"), ("mochila", "bolsa"), ("gorra", "gorra"), ("textil", "camiseta"),
       ("paraguas", "paraguas"), ("lluvia", "paraguas"), ("electr", "usb"), ("calendario", "calendario"),
       ("agenda", "carta"), ("mechero", "mechero")]
def art_de(fam, sub):
    t = (fam + " " + sub).lower()
    for k, v in ART:
        if k in t: return v
    return "flyer"

d = json.load(open(f"{DATA}/list.json"))
fams = d["fams"]
items = d["items"]
grupos = agrupar(items)

cats, prods, usados = [], [], set()
sin_ficha = sin_tramos = sin_foto = 0
for g in grupos:
    v0 = g["variantes"][0]
    fid = ficha_de(g)
    if not fid:
        sin_ficha += 1; continue
    h = open(f"{DATA}/fichas/{fid}.html", encoding="utf-8", errors="replace").read()
    if "fichaproducto" not in h or "</html>" not in h[-3000:].lower():
        os.remove(f"{DATA}/fichas/{fid}.html"); sin_ficha += 1; continue
    fi = leer_ficha(h)
    if not fi["tramos"]:
        sin_tramos += 1; continue
    colores, fotos, refs = {}, {}, {}
    for v in g["variantes"]:
        k = v["color"] or "U"
        fn = foto(v["ref"])
        if os.path.exists(f"{DATA}/img/{fn}"):
            shutil.copyfile(f"{DATA}/img/{fn}", f"{IMG_OUT}/{fn}")
            fotos[k] = "img/" + fn
            usados.add(fn)
        colores[k] = stock(v["stock_txt"])
        refs[k] = v["ref"]
    if not fotos:
        sin_foto += 1; continue
    c = fi["campos"]
    desc = c.get("Descripción", "").replace("\n", " ").strip()
    extra = []
    if c.get("Medidas") and not c["Medidas"].startswith("0.00 x 0.00"):
        extra.append("Medidas: " + c["Medidas"].rstrip(". ") + ".")
    if c.get("Material") and c["Material"].lower() != "consultar":
        extra.append("Material: " + c["Material"].rstrip(". ") + ".")
    if c.get("Medidas Grabación Recomendada"):
        extra.append("Área de marcaje: " + c["Medidas Grabación Recomendada"].rstrip(". ") + ".")
    desc = (desc.rstrip(".") + ". " if desc else "") + " ".join(extra)
    cat = "cf" + next(cid for _, cid, nm in fams if nm == g["fam"])
    # precio de venta: el doble por unidad. Pedido mínimo: 5 unidades (el primer tramo empieza en 5)
    tiers = []
    for q, p in fi["tramos"]:
        q = max(q, MINIMO)
        if tiers and tiers[-1][0] == q: tiers[-1] = [q, round(q * p * 2, 2), ""]
        else: tiers.append([q, round(q * p * 2, 2), ""])
    prods.append(dict(id="cf" + v0["id"], cat=cat, sub=g["sub"], nom=bonito(g["name"]),
                      art=art_de(g["fam"], g["sub"]), pers="", tech=" · ".join(x for x in (g["sub"],) if x) or g["fam"],
                      desc=desc.strip(), ref=g["base"], img=next(iter(fotos.values())),
                      colores=colores, fotos=fotos, refs=refs, prov="cifra", tiers=tiers, badge="", on=True))

for _, cid, nm in fams:
    ps = [p for p in prods if p["cat"] == "cf" + cid]
    if not ps: continue
    cats.append(dict(id="cf" + cid, nom=nm, sub=f"{len(ps)} productos · stock al día", ico=ps[0]["art"],
                     img=ps[0]["img"], prov="cifra"))

# fotos que ya no se usan
for fn in os.listdir(IMG_OUT):
    if fn not in usados: os.remove(f"{IMG_OUT}/{fn}")

codigos = sorted({k for p in prods for k in p["colores"]})
TALLAS = {"XS","S","M","L","XL","XXL","XXXL","3XL"}
def nombre_color(k):
    if k in COLORES and k not in TALLAS: return COLORES[k]
    partes = k.split("-")
    if all(x in COLORES for x in partes):
        talla = [COLORES[x][0] for x in partes if x in TALLAS]
        resto = [x for x in partes if x not in TALLAS]
        hexa = COLORES[resto[0]][1] if resto else "#cccccc"
        nom = " ".join(COLORES[x][0] if i == 0 else COLORES[x][0].lower() for i, x in enumerate(resto))
        return [(nom + " · " if nom else "") + " ".join(talla).replace("Talla", "talla" if nom else "Talla"), hexa]
    return [k, "#cccccc"]
col = {k: nombre_color(k) for k in codigos}
col["U"] = COLORES.get("U", ["Único", "#dddddd"])
out = dict(cats=cats, products=prods, colores=col)
js = ("/* Catálogo de regalo publicitario. Generado automáticamente: no editar a mano.\n"
      "   Precios de venta sin IVA. */\nwindow.CATALOGO = " + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n")
open(f"{WEB}/catalogo.js", "w", encoding="utf-8").write(js)
print(f"{len(prods)} productos, {len(cats)} familias, {sum(len(p['colores']) for p in prods)} colores; "
      f"sin ficha {sin_ficha}, sin tramos {sin_tramos}, sin foto {sin_foto}; "
      f"catalogo.js {len(js)//1024} KB; fotos {len(usados)}")
faltan = [k for k in codigos if col[k][0] == k]
if faltan: print("colores sin nombre:", faltan)
