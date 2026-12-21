"""Actualiza SOLO el stock de public/vista-previa/catalogo.js leyendo de nuevo las
páginas de familias del proveedor (no las fichas). Precios, fotos y textos no se tocan.

Uso (desde la raíz del repo):   python3 herramientas/actualizar_stock.py
Tarda 1-2 horas: el servidor del proveedor atiende una petición cada vez.
Este archivo está FUERA de public: el enlace del proveedor no se publica."""
import re, json, time, html, sys, os, requests

BASE = "https://www.publicatalogue.com/"
COD = "cod=XIQYZB1MZX5Q4ARMLDA9&color=FF0303"
CAT = os.path.join(os.path.dirname(__file__), "..", "public", "vista-previa", "catalogo.js")
S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0"

def get(url):
    for i in range(30):
        try:
            r = S.get(url, timeout=120)
            if r.status_code == 200 and b"</html>" in r.content[-3000:].lower():
                return r.content.decode("utf-8", "replace")
        except Exception:
            pass
        time.sleep(min(3 + i, 20))
    print("FALLA", url, flush=True); return ""

def stock(txt):
    t = txt.replace(" ", "").replace(".", "")
    if t.startswith("+") and t[1:].isdigit(): return "+" + t[1:]
    return int(t) if t.isdigit() else 0

stocks, seen = {}, set()
def walk(parent, cat):
    if cat in seen: return
    seen.add(cat)
    h = get(f"{BASE}catalogo.php?{COD}&parent={parent}&categoria={cat}")
    i = h.find('id="listadoproductos"')
    if i > 0:
        for li in h[i:].split("<li>")[1:]:
            rf = re.search(r'class="refcarrusel">(.*?)</div>', li, re.S)
            st = re.search(r'stock:\s*([^<]*)<', li)
            if rf and st: stocks[re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", rf.group(1)))).strip()] = stock(st.group(1))
    j = h.find("paging_container1")
    if j > 0:
        for p, c in re.findall(r'href="catalogo\.php\?' + re.escape(COD) + r'&parent=(\d+)&categoria=(\d+)">&#8226;', h[j:]):
            walk(p, c)

home = get(BASE + "catalogo.php?" + COD)
for p, c in dict.fromkeys(re.findall(r'href="catalogo\.php\?' + re.escape(COD) + r'&parent=(\d+)&categoria=(\d+)">[^<]+</a>', home)):
    walk(p, c)
    print(len(seen), "páginas,", len(stocks), "referencias", flush=True)

js = open(CAT, encoding="utf-8").read()
cab, datos = js.split("window.CATALOGO = ", 1)
cat = json.loads(datos.rstrip().rstrip(";"))
cambios = agotados = 0
for p in cat["products"]:
    for k, ref in p.get("refs", {}).items():
        nuevo = stocks.get(ref, 0)          # si ya no aparece en el catálogo: sin stock
        if p["colores"].get(k) != nuevo:
            p["colores"][k] = nuevo; cambios += 1
            if nuevo == 0: agotados += 1
open(CAT, "w", encoding="utf-8").write(cab + "window.CATALOGO = " + json.dumps(cat, ensure_ascii=False, separators=(",", ":")) + ";\n")
print(f"Stock actualizado: {cambios} colores cambiados ({agotados} sin stock).", flush=True)
if len(stocks) < 500:
    print("AVISO: se han leído muy pocas referencias; revisar antes de publicar.", flush=True); sys.exit(2)
