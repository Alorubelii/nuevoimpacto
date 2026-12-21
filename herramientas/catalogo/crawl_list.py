"""Recorre familias y subfamilias del catálogo. Cada página se guarda en
data/listas/ para poder reanudar. Al final escribe data/list.json."""
import re, json, time, sys, html, os, requests

BASE = "https://www.publicatalogue.com/"
COD = "cod=XIQYZB1MZX5Q4ARMLDA9&color=FF0303"
D = "/home/claude/data/listas"; os.makedirs(D, exist_ok=True)
OUT = "/home/claude/data/list.json"
S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0"

def get(url, key):
    f = f"{D}/{key}.html"
    if os.path.exists(f):
        return open(f, encoding="utf-8", errors="replace").read()
    for i in range(40):
        try:
            r = S.get(url, timeout=120)
            if r.status_code == 200 and b"</html>" in r.content[-3000:].lower():
                open(f, "wb").write(r.content)
                return r.content.decode("utf-8", "replace")
        except Exception:
            pass
        time.sleep(min(3 + i, 20))
    print("FALLA", url, file=sys.stderr, flush=True)
    return ""

def clean(t):
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()

home = get(BASE + "catalogo.php?" + COD, "home")
fams = []
for m in re.finditer(r'href="catalogo\.php\?' + re.escape(COD) + r'&parent=(\d+)&categoria=(\d+)">([^<]+)</a>', home):
    if m.group(2) not in [f[1] for f in fams]:
        fams.append((m.group(1), m.group(2), html.unescape(m.group(3)).strip()))

items = {}

def parse_list(h, fam, sub):
    i = h.find('id="listadoproductos"')
    if i < 0: return 0
    n = 0
    for li in h[i:].split("<li>")[1:]:
        m = re.search(r'producto_id=(\d+)', li)
        if not m: continue
        pid = m.group(1)
        nm = re.search(r'class="nombrecarrusel">(.*?)</a>', li, re.S)
        rf = re.search(r'class="refcarrusel">(.*?)</div>', li, re.S)
        img = re.search(r'<img src="([^"]+)"', li)
        st = re.search(r'stock:\s*([^<]*)<', li)
        pr = re.search(r'</div>\s*([\d.,]+)\s*€', li)
        if pid not in items and nm and rf:
            items[pid] = dict(id=pid, name=clean(nm.group(1)), ref=clean(rf.group(1)),
                              thumb=img.group(1) if img else "", stock_txt=st.group(1).strip() if st else "",
                              desde=pr.group(1) if pr else "", fam=fam, sub=sub)
        n += 1
    return n

seen = set()
def walk(cat, parent, fam, sub, depth=0):
    if cat in seen: return
    seen.add(cat)
    h = get(BASE + f"catalogo.php?{COD}&parent={parent}&categoria={cat}", f"c{cat}")
    n = parse_list(h, fam, sub)
    j = h.find('paging_container1')
    kids = re.findall(r'href="catalogo\.php\?' + re.escape(COD) + r'&parent=(\d+)&categoria=(\d+)">&#8226;\s*([^<]+)</a>', h[j:]) if j > 0 else []
    print("  " * depth, fam, "/", sub, n, "prod", len(kids), "subs", flush=True)
    for p, c, nm in kids:
        nm = html.unescape(nm).strip()
        walk(c, p, fam, nm if depth == 0 else sub + " / " + nm, depth + 1)
    json.dump(dict(fams=fams, items=list(items.values())), open(OUT + ".tmp", "w"), ensure_ascii=False)
    os.replace(OUT + ".tmp", OUT)

for parent, cid, fname in fams:
    walk(cid, parent, fname, "")
print("FIN", len(items), "variantes", flush=True)
