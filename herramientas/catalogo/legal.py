"""Genera las páginas legales de la vista previa (public/vista-previa/legal/).
Plantilla: los datos que faltan van marcados como PENDIENTE y se cambian aquí arriba."""
import os, datetime

DAT = dict(
    razon="Nuevo Impacto Soluciones Gráficas S.L.",
    marca="Nuevo Impacto",
    cif="[PENDIENTE: CIF]",
    registro="[PENDIENTE: datos del Registro Mercantil de Ciudad Real — tomo, folio, hoja]",
    dir="C/ Orense, 17, 13700 Tomelloso (Ciudad Real)",
    tel="926 505 821",
    email="pedidos@nuevoimpacto.es",
    web="nuevoimpacto.es",
    fecha=datetime.date.today().strftime("%d/%m/%Y"),
)
OUT = "/home/claude/nuevoimpacto/public/vista-previa/legal"
os.makedirs(OUT, exist_ok=True)

CSS = """
:root{--ink:#1E2832;--muted:#5F6A76;--line:#D7DDE4;--acc:#D4181F;--fondo:#F5F7F9}
*{box-sizing:border-box}
body{margin:0;background:var(--fondo);color:var(--ink);font:17px/1.65 Inter,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
header{background:#fff;border-bottom:1px solid var(--line)}
header .w{display:flex;align-items:center;justify-content:space-between;gap:12px;min-height:68px}
.w{max-width:820px;margin:0 auto;padding:0 20px}
.marca{font-weight:800;font-size:20px;color:var(--ink);text-decoration:none;letter-spacing:-.01em}
.marca span{color:var(--acc)}
.volver{display:inline-flex;align-items:center;min-height:46px;padding:0 18px;border-radius:12px;border:2px solid var(--line);
  color:var(--ink);text-decoration:none;font-weight:600;font-size:15px;background:#fff}
main{background:#fff;margin:28px auto;border-radius:18px;padding:34px 28px;max-width:820px;box-shadow:0 2px 4px #0000000a,0 12px 32px #00000012}
h1{font-size:32px;line-height:1.15;margin:0 0 6px}
.act{color:var(--muted);font-size:14px;margin:0 0 26px}
h2{font-size:21px;margin:30px 0 8px}
p,li{margin:0 0 12px}
ul{padding-left:22px}
.resumen{background:#FFF7E6;border:1px solid #F2D39B;border-radius:12px;padding:16px 18px;margin-bottom:24px}
.pend{background:#FFE9A8;padding:0 4px;border-radius:4px;font-weight:600}
table{border-collapse:collapse;width:100%;margin:8px 0 16px;font-size:15px}
td,th{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}
nav.otros{display:flex;flex-wrap:wrap;gap:10px;margin-top:30px;padding-top:20px;border-top:1px solid var(--line)}
nav.otros a{color:var(--ink);font-weight:600}
@media(max-width:600px){main{margin:0;border-radius:0;padding:26px 18px}h1{font-size:26px}}
"""

PAGINAS = [
 ("aviso-legal", "Aviso legal", "Quién está detrás de esta web y las normas para usarla.", """
<h2>1. Datos de la empresa</h2>
<p>En cumplimiento de la Ley 34/2002, de servicios de la sociedad de la información y de comercio electrónico (LSSI-CE), le informamos de que esta web pertenece a:</p>
<table>
<tr><th>Empresa</th><td>{razon}</td></tr>
<tr><th>CIF</th><td>{cif}</td></tr>
<tr><th>Domicilio</th><td>{dir}</td></tr>
<tr><th>Teléfono</th><td>{tel}</td></tr>
<tr><th>Correo</th><td>{email}</td></tr>
<tr><th>Registro</th><td>{registro}</td></tr>
</table>
<h2>2. Uso de la web</h2>
<p>Quien navega por esta web se compromete a usarla de buena fe y conforme a la ley. No está permitido usarla para actividades ilícitas ni para dañar la web, a {marca} o a terceros.</p>
<h2>3. Contenidos y propiedad intelectual</h2>
<p>Los textos, el diseño, los logotipos y el resto de contenidos de la web son de {razon} o se usan con permiso de sus dueños. Las fotografías de los productos de regalo publicitario se publican con autorización del proveedor. No se pueden copiar ni usar con fines comerciales sin permiso.</p>
<p>Cuando un cliente nos envía un logotipo, una foto o un texto para personalizar un producto, nos asegura que tiene derecho a usarlo. {marca} no se hace responsable del uso de material ajeno que el cliente no esté autorizado a utilizar.</p>
<h2>4. Responsabilidad</h2>
<p>Ponemos todo el cuidado en que la información (precios, colores, existencias) sea correcta, pero puede haber errores o cambios. Si detectamos un error en un pedido, le avisaremos antes de seguir adelante. Las existencias que se muestran son orientativas y se confirman al aceptar el pedido.</p>
<h2>5. Enlaces</h2>
<p>Si la web enlaza a páginas de otras empresas, {marca} no responde de su contenido.</p>
<h2>6. Ley aplicable</h2>
<p>Esta web se rige por la ley española. Para cualquier conflicto, las partes se someten a los juzgados y tribunales que correspondan según la ley; si usted es consumidor, a los de su domicilio.</p>
"""),
 ("privacidad", "Política de privacidad", "Qué datos suyos usamos, para qué y cómo puede pedirnos que los borremos.", """
<div class="resumen"><b>En pocas palabras:</b> usamos sus datos solo para preparar y entregar su pedido, contestar a sus consultas y hacer las facturas. No los vendemos ni los cedemos a nadie para publicidad. Puede pedir verlos, corregirlos o borrarlos escribiendo a {email}.</div>
<h2>1. Responsable</h2>
<p>{razon} · CIF {cif} · {dir} · {tel} · {email}</p>
<h2>2. Qué datos tratamos</h2>
<ul>
<li>Los que usted nos da al hacer un pedido o una consulta: nombre, empresa, teléfono, correo, dirección de entrega y datos de facturación.</li>
<li>Los archivos que nos envía para personalizar los productos (logotipos, fotos, textos).</li>
<li>Los datos del pago necesarios para comprobarlo. Si paga con tarjeta o Bizum, los datos de la tarjeta los trata directamente la pasarela del banco (Redsys); nosotros no los vemos ni los guardamos.</li>
</ul>
<h2>3. Para qué los usamos y con qué base legal</h2>
<table>
<tr><th>Finalidad</th><th>Base legal</th></tr>
<tr><td>Preparar, fabricar y entregar su pedido</td><td>Contrato con usted</td></tr>
<tr><td>Contestar a sus consultas y presupuestos</td><td>Su consentimiento al escribirnos</td></tr>
<tr><td>Hacer facturas y llevar la contabilidad</td><td>Obligación legal</td></tr>
<tr><td>Enviarle ofertas, solo si usted lo pide</td><td>Su consentimiento (lo puede retirar cuando quiera)</td></tr>
</table>
<h2>4. Cuánto tiempo los guardamos</h2>
<p>Mientras dure la relación comercial y, después, el tiempo que obliga la ley (por ejemplo, seis años para la documentación contable y fiscal). Los archivos para personalizar se borran cuando ya no hacen falta para el pedido o para repetirlo.</p>
<h2>5. A quién se comunican</h2>
<p>Solo a quien hace falta para cumplir el pedido o la ley: empresas de transporte para la entrega, el banco o la pasarela de pago, la gestoría y las administraciones públicas cuando la ley lo exige. Los proveedores que nos prestan servicios técnicos (alojamiento de la web) solo tratan los datos por encargo nuestro.</p>
<h2>6. Sus derechos</h2>
<p>Puede pedir ver sus datos, corregirlos, borrarlos, limitar su uso, oponerse o llevárselos a otra empresa. Escriba a {email} o venga a {dir}, indicando qué pide y acreditando quién es. Si cree que no hemos atendido bien su petición, puede reclamar ante la Agencia Española de Protección de Datos (www.aepd.es).</p>
<h2>7. Seguridad</h2>
<p>Aplicamos medidas razonables para que sus datos no se pierdan ni los vea nadie sin permiso. La web funciona con conexión segura (https).</p>
"""),
 ("cookies", "Política de cookies", "Qué guarda esta web en su navegador.", """
<div class="resumen"><b>En pocas palabras:</b> esta web no usa cookies de publicidad ni de seguimiento. Solo guarda en su navegador lo necesario para que funcione, como su cesta de la compra.</div>
<h2>1. Qué guardamos</h2>
<table>
<tr><th>Qué</th><th>Para qué</th><th>Cuánto dura</th></tr>
<tr><td>Cesta de la compra</td><td>Recordar los productos que ha añadido mientras compra</td><td>Hasta que la vacíe o borre los datos del navegador</td></tr>
<tr><td>Datos de funcionamiento de la web</td><td>Que la tienda cargue bien y recuerde sus preferencias</td><td>Hasta que borre los datos del navegador</td></tr>
</table>
<p>Son datos técnicos necesarios para el servicio que usted pide. Por eso la ley no exige pedir permiso para guardarlos (art. 22.2 LSSI-CE).</p>
<h2>2. Servicios de terceros</h2>
<p>Para mostrar los tipos de letra, la web los carga desde Google Fonts, que puede recibir la dirección de internet (IP) de su dispositivo. Si en el futuro se añaden estadísticas o publicidad, se le pedirá permiso antes con un aviso.</p>
<h2>3. Cómo borrarlo</h2>
<p>Puede borrar estos datos cuando quiera desde la configuración de su navegador (apartado de privacidad o de borrar datos de navegación).</p>
"""),
 ("condiciones", "Condiciones de venta", "Cómo se hacen los pedidos, los precios, los plazos y las devoluciones.", """
<div class="resumen"><b>En pocas palabras:</b> los precios no llevan IVA. El pedido mínimo es de 5 unidades. Antes de fabricar un producto personalizado le enviamos una prueba para que la apruebe. Los productos personalizados no se pueden devolver, salvo que lleguen con un defecto o no coincidan con la prueba aprobada.</div>
<h2>1. Quién vende</h2>
<p>{razon} · CIF {cif} · {dir} · {tel} · {email}</p>
<h2>2. Cómo se hace un pedido</h2>
<ul>
<li>Elija el producto, el color y las unidades (mínimo 5). Si lo quiere personalizado, suba su logo o escriba el texto.</li>
<li>Al enviar el pedido le confirmamos por teléfono o correo las existencias, el precio final y el plazo.</li>
<li>En los productos personalizados le mandamos una prueba (boceto) antes de fabricar. No empezamos hasta que usted la aprueba.</li>
</ul>
<h2>3. Precios</h2>
<p>Los precios están en euros y <b>no incluyen IVA</b> ({iva}). El precio por unidad baja según la cantidad, por tramos. El marcaje o personalización, los gastos de envío y los posibles cargos por diseño se indican antes de confirmar el pedido.</p>
<h2>4. Pago</h2>
<p>Puede pagar por transferencia, Bizum o con tarjeta cuando esté disponible. En los productos personalizados podemos pedir una parte por adelantado, que se le indica al confirmar el pedido.</p>
<h2>5. Plazos y entrega</h2>
<p>El plazo empieza a contar cuando aprueba la prueba y recibimos el pago acordado. Se lo indicamos en cada pedido. Puede recogerlo en nuestra tienda de Tomelloso o recibirlo en la dirección que nos diga.</p>
<h2>6. Devoluciones y derecho de desistimiento</h2>
<p>Si usted es consumidor, puede desistir de la compra de productos <b>sin personalizar</b> en un plazo de 14 días naturales desde que los recibe, avisándonos por escrito a {email}. Le devolveremos el importe en un máximo de 14 días desde que recibamos el producto en buen estado. Los gastos de devolución corren por su cuenta.</p>
<p>No existe derecho de desistimiento para los productos <b>personalizados</b> o hechos según sus indicaciones (con su logo, foto o texto), conforme al artículo 103 c) de la Ley General para la Defensa de los Consumidores y Usuarios.</p>
<h2>7. Garantía y defectos</h2>
<p>Si un producto llega con un defecto, roto o no coincide con la prueba que aprobó, avísenos en los 7 días siguientes a recibirlo con una foto. Lo repetimos o le devolvemos el dinero. Los productos tienen la garantía legal que marca la ley.</p>
<p>Las pequeñas diferencias de tono entre la pantalla y el producto real, o en la posición del marcaje dentro del área prevista, son propias de la fabricación y no se consideran defecto.</p>
<h2>8. Reclamaciones</h2>
<p>Puede escribirnos a {email} o pedir hojas de reclamaciones en nuestra tienda. Estas condiciones se rigen por la ley española.</p>
"""),
]

NAV = [(s, t) for s, t, _, _ in PAGINAS]
for slug, titulo, sub, cuerpo in PAGINAS:
    d = dict(DAT, iva="21 %")
    html_cuerpo = cuerpo.format(**d)
    html_cuerpo = html_cuerpo.replace("[PENDIENTE", '<span class="pend">[PENDIENTE').replace("]", "]</span>") if "[PENDIENTE" in html_cuerpo else html_cuerpo
    otros = " · ".join(f'<a href="{s}.html">{t}</a>' for s, t in NAV if s != slug)
    page = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{titulo} · {DAT['marca']}</title>
<meta name="robots" content="noindex">
<style>{CSS}</style></head>
<body>
<header><div class="w"><a class="marca" href="../">Nuevo <span>Impacto</span></a><a class="volver" href="../">← Volver a la tienda</a></div></header>
<main>
<h1>{titulo}</h1>
<p class="act">{sub} · Actualizada el {DAT['fecha']}</p>
{html_cuerpo}
<nav class="otros">{otros}</nav>
</main>
</body></html>
"""
    open(f"{OUT}/{slug}.html", "w", encoding="utf-8").write(page)
print("ok", [s for s, *_ in PAGINAS])
