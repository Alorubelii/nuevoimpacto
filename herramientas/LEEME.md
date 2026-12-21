# Herramientas (no se publican)

Nada de esta carpeta está en `public`, así que no llega a la web.

- `actualizar_stock.py`: vuelve a leer el stock del proveedor y actualiza `public/vista-previa/catalogo.js`. No toca precios, fotos ni textos. Tarda 1-2 horas.
- `catalogo/`: los scripts que montaron el catálogo completo:
  1. `crawl_list.py` recorre las familias.
  2. `crawl_detail.py` baja una ficha por producto.
  3. `fotos.py` baja y optimiza las fotos.
  4. `build.py` genera `catalogo.js` con el precio de venta al doble del proveedor y un mínimo de 5 unidades.
  5. `legal.py` genera las páginas legales.

  Guardan los datos en `/home/claude/data` (fuera del repo).
