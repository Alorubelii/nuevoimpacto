/**
 * ============================================================================
 *  SERVIDOR DE LA WEB · Nuevo Impacto Soluciones Gráficas
 * ============================================================================
 *  Cloudflare sirve la carpeta "public" tal cual. Este pequeño servidor solo
 *  atiende dos direcciones, las de los pagos con tarjeta y Bizum por Redsys:
 *
 *    POST /api/redsys/firmar   la tienda pide el formulario de pago firmado
 *    POST /api/redsys/aviso    el banco avisa de si el pago ha ido bien
 *
 *  Todo lo demás (la web, las fotos...) lo sirve Cloudflare sin pasar por aquí.
 *
 *  POR QUÉ HACE FALTA
 *  Redsys obliga a firmar cada pago con una clave secreta que da el banco.
 *  Esa clave no puede estar en la web: cualquiera la vería. Por eso se guarda
 *  como "secreto" en Cloudflare y solo la usa este servidor.
 *
 *  CONFIGURACIÓN (en Cloudflare > Workers > nuevoimpacto > Settings > Variables):
 *    REDSYS_CLAVE     SECRETO. Clave SHA-256 que da el banco.  (npx wrangler secret put REDSYS_CLAVE)
 *    REDSYS_COMERCIO  número de comercio (FUC), 9 dígitos
 *    REDSYS_TERMINAL  terminal, normalmente 1
 *    REDSYS_ENTORNO   "pruebas" (por defecto) o "real"
 *    REDSYS_ACTIVO    "si" para encender los pagos. Mientras no lo esté, no se firma nada.
 *    AVISO_CLAVE      (opcional) clave de Web3Forms para recibir un correo con cada pago
 *    WEB_RUTA         (opcional) dónde está la tienda, por defecto /vista-previa/
 *
 *  PRUEBAS: con REDSYS_ENTORNO=pruebas se usa el entorno de test de Redsys
 *  (sis-t), con las tarjetas de prueba que da el banco. No se mueve dinero.
 * ============================================================================
 */
import { des3cbc } from './des3.js';

const ENTORNOS = {
  pruebas: 'https://sis-t.redsys.es:25443/sis/realizarPago',
  real: 'https://sis.redsys.es/sis/realizarPago'
};

const te = new TextEncoder();
const b64 = (u8) => btoa(String.fromCharCode(...u8));
const deB64 = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
const b64aTexto = (s) => new TextDecoder().decode(deB64(s));
const textoAB64 = (t) => b64(te.encode(t));
const normal = (s) => String(s || '').replace(/-/g, '+').replace(/_/g, '/');

async function firmar(claveB64, pedido, parametrosB64) {
  const claveDerivada = des3cbc(deB64(claveB64), te.encode(pedido));
  const k = await crypto.subtle.importKey('raw', claveDerivada, { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return b64(new Uint8Array(await crypto.subtle.sign('HMAC', k, te.encode(parametrosB64))));
}

// Redsys admite 12 caracteres y los 4 primeros deben ser números.
function pedidoRedsys(ref) {
  const dig = (String(ref).match(/\d/g) || []).join('').slice(-8).padStart(8, '0');
  const let_ = (String(ref).match(/[A-Za-z]/g) || []).join('').toUpperCase().slice(0, 4);
  return (dig + let_).slice(0, 12);
}

const json = (obj, status = 200) => new Response(JSON.stringify(obj), {
  status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' }
});

async function apiFirmar(req, env) {
  if (env.REDSYS_ACTIVO !== 'si' || !env.REDSYS_CLAVE || !env.REDSYS_COMERCIO) {
    return json({ error: 'El pago con tarjeta todavía no está activado.' }, 503);
  }
  let d;
  try { d = await req.json(); } catch { return json({ error: 'Datos no válidos' }, 400); }
  const centimos = Math.round(Number(d.importe) * 100);
  if (!d.referencia || !Number.isFinite(centimos) || centimos <= 0 || centimos > 5000000) {
    return json({ error: 'Falta la referencia o el importe' }, 400);
  }
  // OJO: el importe lo manda el navegador. Mientras los pedidos se revisen a mano
  // antes de fabricar es asumible; si se automatiza, hay que leerlo de la base de datos.
  const web = new URL(req.url).origin;
  const ruta = env.WEB_RUTA || '/vista-previa/';
  const pedido = pedidoRedsys(d.referencia);
  const p = {
    DS_MERCHANT_AMOUNT: String(centimos),
    DS_MERCHANT_ORDER: pedido,
    DS_MERCHANT_MERCHANTCODE: String(env.REDSYS_COMERCIO),
    DS_MERCHANT_CURRENCY: '978',
    DS_MERCHANT_TRANSACTIONTYPE: '0',
    DS_MERCHANT_TERMINAL: String(env.REDSYS_TERMINAL || '1'),
    DS_MERCHANT_PRODUCTDESCRIPTION: String(d.descripcion || 'Pedido ' + d.referencia).slice(0, 125),
    DS_MERCHANT_MERCHANTURL: `${web}/api/redsys/aviso`,
    DS_MERCHANT_URLOK: `${web}${ruta}?pago=ok&ref=${encodeURIComponent(d.referencia)}`,
    DS_MERCHANT_URLKO: `${web}${ruta}?pago=ko&ref=${encodeURIComponent(d.referencia)}`
  };
  if (d.bizum) p.DS_MERCHANT_PAYMETHODS = 'z';   // abre directamente Bizum
  const parametros = textoAB64(JSON.stringify(p));
  return json({
    url: ENTORNOS[env.REDSYS_ENTORNO === 'real' ? 'real' : 'pruebas'],
    Ds_SignatureVersion: 'HMAC_SHA256_V1',
    Ds_MerchantParameters: parametros,
    Ds_Signature: await firmar(env.REDSYS_CLAVE, pedido, parametros),
    pedidoRedsys: pedido
  });
}

async function apiAviso(req, env) {
  if (!env.REDSYS_CLAVE) return new Response('No configurado', { status: 503 });
  const f = new URLSearchParams(await req.text());
  const parametros = f.get('Ds_MerchantParameters');
  if (!parametros) return new Response('Faltan datos', { status: 400 });
  const datos = JSON.parse(b64aTexto(normal(parametros)));
  const pedido = datos.Ds_Order || datos.DS_ORDER;
  const esperada = await firmar(env.REDSYS_CLAVE, pedido, parametros);
  if (normal(esperada) !== normal(f.get('Ds_Signature'))) return new Response('Firma incorrecta', { status: 403 });
  const codigo = parseInt(datos.Ds_Response, 10);
  const pagado = codigo >= 0 && codigo <= 99;
  if (env.AVISO_CLAVE) {
    await fetch('https://api.web3forms.com/submit', {
      method: 'POST', headers: { 'content-type': 'application/json', accept: 'application/json' },
      body: JSON.stringify({
        access_key: env.AVISO_CLAVE,
        subject: pagado ? `Pago recibido · pedido ${pedido}` : `Pago NO completado · pedido ${pedido}`,
        from_name: 'Nuevo Impacto (pagos)',
        Pedido: pedido,
        Importe: (Number(datos.Ds_Amount) / 100).toFixed(2).replace('.', ',') + ' €',
        Resultado: pagado ? 'Pagado' : `No pagado (código ${datos.Ds_Response})`,
        Fecha: `${decodeURIComponent(datos.Ds_Date || '')} ${decodeURIComponent(datos.Ds_Hour || '')}`
      })
    }).catch(() => {});
  }
  return new Response('OK');   // Redsys solo espera un 200
}

export default {
  async fetch(req, env) {
    const u = new URL(req.url);
    if (u.pathname === '/api/redsys/firmar' && req.method === 'POST') return apiFirmar(req, env);
    if (u.pathname === '/api/redsys/aviso' && req.method === 'POST') return apiAviso(req, env);
    if (u.pathname.startsWith('/api/')) return json({ error: 'No encontrado' }, 404);
    return env.ASSETS.fetch(req);
  }
};

export { firmar, pedidoRedsys };
