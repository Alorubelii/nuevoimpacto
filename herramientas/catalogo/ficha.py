import re, html

def clean(t):
    t = re.sub(r"<br\s*/?>", "\n", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t).replace("\xa0", " ")
    return "\n".join(re.sub(r"[ \t]+", " ", l).strip() for l in t.split("\n")).strip()

def num(s):
    return float(s.replace(".", "").replace(",", "."))

def leer_ficha(h):
    """Devuelve dict con tramos [(cantidad, precio_unidad_proveedor)], textos y caja."""
    d = {}
    m = re.search(r'class="variosprecios".*?</table>', h, re.S)
    tr = []
    if m:
        for q, p in re.findall(r'<td[^>]*>\s*([\d.]+)\s*</td>\s*<td[^>]*>\s*([\d.,]+)\s*€', m.group(0)):
            tr.append((int(q.replace(".", "")), num(p)))
    d["tramos"] = tr
    m = re.search(r'id="stockdisp">(.*?)</span>', h, re.S)
    d["stock"] = clean(m.group(1)) if m else ""
    i = h.find('bloque-product-description')
    blk = h[i:i + 6000] if i > 0 else ""
    blk = blk[:blk.find("<!--")] if "<!--" in blk else blk
    campos = {}
    for k, v in re.findall(r'<strong>([^<:]+):?</strong>\s*(?:<br>)?(.*?)(?=<strong>|$)', blk, re.S):
        campos[clean(k).rstrip(":").strip()] = clean(v)
    d["campos"] = campos
    for k, pat in (("caja", r'id="numcaja">(\d+)'),):
        m = re.search(pat, h)
        d[k] = int(m.group(1)) if m else None
    m = re.search(r'<td align="left" style="font-size: 16px; font-weight: bold;">(.*?)</td>', h, re.S)
    d["titulo"] = clean(m.group(1)) if m else ""
    return d

if __name__ == "__main__":
    import sys, json
    print(json.dumps(leer_ficha(open(sys.argv[1], encoding="utf-8", errors="replace").read()), ensure_ascii=False, indent=1))
