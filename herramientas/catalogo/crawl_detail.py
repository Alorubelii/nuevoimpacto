"""Descarga la ficha de UNA variante por producto (los tramos y la descripción son
comunes a todos los colores). Reanudable: guarda cada ficha en data/fichas/<id>.html"""
import re, json, time, sys, os, requests
sys.path.insert(0, os.path.dirname(__file__))
from grupos import agrupar, ficha_de

BASE = "https://www.publicatalogue.com/"
COD = "cod=XIQYZB1MZX5Q4ARMLDA9&color=FF0303"
D = "/home/claude/data/fichas"
os.makedirs(D, exist_ok=True)
S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0"

def pendientes():
    for _ in range(30):
        try:
            items = json.load(open("/home/claude/data/list.json"))["items"]; break
        except Exception:
            time.sleep(2)
    return [g["variantes"][0]["id"] for g in agrupar(items) if not ficha_de(g)]

t0 = time.time(); n = 0
while True:
    todo = pendientes()
    fin = "FIN" in open("/home/claude/data/list.log").read()
    print(time.strftime("%H:%M"), len(todo), "fichas pendientes", flush=True)
    if not todo:
        if fin: break
        time.sleep(60); continue
    for pid in todo[:20]:
        for i in range(40):
            try:
                r = S.get(f"{BASE}catalogo.php?producto_id={pid}&{COD}", timeout=120)
                if r.status_code == 200 and b"fichaproducto" in r.content:
                    open(f"{D}/{pid}.html", "wb").write(r.content); n += 1; break
            except Exception:
                pass
            time.sleep(min(3 + i, 20))
print("FIN", n, flush=True)
