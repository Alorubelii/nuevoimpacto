"""Baja la foto 500x500 de cada variante y la guarda optimizada en WebP (480 px).
Reanudable. Uso: fotos.py  (relee list.json en cada pasada)"""
import json, os, io, time, sys, requests
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

BASE = "https://www.publicatalogue.com/"
OUT = "/home/claude/data/img"; os.makedirs(OUT, exist_ok=True)
BAD = "/home/claude/data/img_fallo.txt"
S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0"

def nombre(ref):
    return "".join(c if c.isalnum() or c in "-_" else "_" for c in ref) + ".webp"

def baja(it):
    dst = f"{OUT}/{nombre(it['ref'])}"
    if os.path.exists(dst): return "ya"
    th = it.get("thumb") or ""
    urls = []
    if "-120x120." in th: urls.append(BASE + th.replace("-120x120.", "-500x500."))
    urls.append(BASE + f"image/cache/data/{it['ref'].replace('/', '-')}-500x500.jpg")
    if th: urls.append(BASE + th)
    for u in urls:
        for i in range(4):
            try:
                r = S.get(u, timeout=60)
                if r.status_code == 200 and len(r.content) > 500:
                    im = Image.open(io.BytesIO(r.content)).convert("RGB")
                    im.thumbnail((480, 480), Image.LANCZOS)
                    im.save(dst, "WEBP", quality=78, method=4)
                    return "ok"
                if r.status_code == 404: break
            except Exception:
                pass
            time.sleep(2 + i * 2)
    return "fallo"

final = len(sys.argv) > 1
while True:
    try:
        d = json.load(open("/home/claude/data/list.json"))
    except Exception:
        time.sleep(30); continue
    its = [it for it in d["items"] if not os.path.exists(f"{OUT}/{nombre(it['ref'])}")]
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(baja, its))
    fallos = [it["ref"] for it, r in zip(its, res) if r == "fallo"]
    open(BAD, "w").write("\n".join(fallos))
    print(time.strftime("%H:%M"), len(its), "intentadas,", len(fallos), "fallos", flush=True)
    if final: break
    time.sleep(120)
