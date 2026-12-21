import re, os
from collections import Counter

FICHAS = "/home/claude/data/fichas"

def base_color(ref):
    """'E-051-AM-FL' -> ('E-051', 'AM-FL');  '10015-AZ' -> ('10015', 'AZ');  'Z-1022' -> ('Z-1022', '')"""
    m = re.match(r"^(.+?\d[^-]*)((?:-[A-Z]{1,4}[0-9]?)+)$", ref)
    if m:
        return m.group(1), m.group(2)[1:]
    m = re.match(r"^(.+?)-([A-Z]{1,4}[0-9]?)$", ref)
    return (m.group(1), m.group(2)) if m else (ref, "")

def agrupar(items):
    """Junta las variantes de color de un mismo modelo (misma ref. base y mismo precio 'desde')."""
    g = {}
    for it in items:
        b, c = base_color(it["ref"])
        k = (b, it.get("desde", ""))
        if k not in g:
            g[k] = dict(base=b, fam=it["fam"], sub=it["sub"], variantes=[], _n=Counter())
        if any(v["ref"] == it["ref"] for v in g[k]["variantes"]):
            continue
        g[k]["variantes"].append(dict(it, color=c))
        g[k]["_n"][it["name"]] += 1
    out = []
    for v in g.values():
        n = v.pop("_n")
        nombres = list(n)
        if len(nombres) > 1:
            # p. ej. "POLO STREET MOSTAZA L" / "POLO STREET NEGRO M": se queda lo común
            pal = [x.split() for x in nombres]
            comun = []
            for ws in zip(*pal):
                if all(w == ws[0] for w in ws): comun.append(ws[0])
                else: break
            fin = []
            for ws in zip(*[list(reversed(x)) for x in pal]):
                if all(w == ws[0] for w in ws): fin.insert(0, ws[0])
                else: break
            if len(comun) + len(fin) > min(len(x) for x in pal): fin = []
            v["name"] = " ".join(comun + fin) if len(comun) >= 2 else n.most_common(1)[0][0]
        else:
            v["name"] = nombres[0]
        out.append(v)
    return out

def ficha_de(g):
    """id de la variante cuya ficha ya está bajada (o None)."""
    for v in g["variantes"]:
        if os.path.exists(f"{FICHAS}/{v['id']}.html"):
            return v["id"]
    return None
