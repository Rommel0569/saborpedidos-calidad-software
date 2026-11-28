// Acceso a la API: token CSRF, errores con el mensaje del servidor y contador de operaciones en curso.

export type Rol = 'ADMIN' | 'MESERO' | 'COCINA' | 'CAJERO';
export type EstadoPedido = 'PENDIENTE' | 'EN_PREPARACION' | 'LISTO' | 'ENTREGADO' | 'CERRADO' | 'ANULADO';

export interface Usuario { username: string; nombre: string; rol: Rol }
export interface Cuenta { id: number; username: string; nombre: string; rol: Rol; activo: boolean }
export interface Mesa { id: number; numero: number; estado: 'LIBRE' | 'OCUPADA' }
export interface Producto { id: number; nombre: string; precio: number; categoria: string; activo: boolean; agotado: boolean }
export interface Categoria { id: number; nombre: string; activa: boolean; productos: number }
export interface Linea {
  productoId: number; producto: string; cantidad: number; precioUnitario: number; subtotal: number; nota: string | null;
}
export interface Pedido {
  id: number; mesaId: number; mesaNumero: number; estado: EstadoPedido; estadoEtiqueta: string;
  total: number; mesero: string; fechaCreacion: string; minutos: number; items: Linea[];
}
export interface Cambio { desde: string | null; hasta: string; usuario: string; fecha: string }
export interface Ventas {
  cantidadPedidos: number; totalVentas: number;
  pagos: { id: number; pedidoId: number; fecha: string; total: number; cajero: string; forma: string; referencia: string | null }[];
  porForma: { forma: string; cobros: number; total: number }[];
  masVendidos: { nombre: string; cantidad: number; importe: number }[];
}
export interface Evento {
  id: number; fecha: string; usuario: string; accion: string; entidad: string | null; entidadId: number | null; resultado: string;
}

export class ErrorApi extends Error {
  constructor(public estado: number, mensaje: string) { super(mensaje); }
}

let pendientes = 0;
const marcar = () => { document.body.dataset.pendientes = String(pendientes); };

/** Mientras dura la operación, <body data-pendientes> es mayor que cero (lo usan las pruebas de navegador). */
export async function ocupado<T>(operacion: () => Promise<T>): Promise<T> {
  pendientes++;
  marcar();
  try {
    return await operacion();
  } finally {
    // se libera después de que React haya pintado el resultado
    setTimeout(() => { pendientes--; marcar(); }, 40);
  }
}

let csrf: { cabecera: string; token: string } | null = null;
export const olvidarCsrf = () => { csrf = null; };

let alExpirar = () => {};
export const alExpirarSesion = (f: () => void) => { alExpirar = f; };

async function tokenCsrf() {
  if (!csrf) {
    const r = await fetch('/api/auth/csrf', { credentials: 'same-origin' });
    if (!r.ok) throw new ErrorApi(r.status, 'No se pudo preparar la sesión');
    csrf = await r.json();
  }
  return csrf!;
}

interface Opciones { cuerpo?: unknown; formulario?: Record<string, string> }

async function enviar(metodo: string, ruta: string, op: Opciones, reintento: boolean): Promise<Response> {
  const cabeceras: Record<string, string> = { Accept: 'application/json' };
  let body: BodyInit | undefined;
  if (op.cuerpo !== undefined) {
    cabeceras['Content-Type'] = 'application/json';
    body = JSON.stringify(op.cuerpo);
  }
  if (op.formulario) body = new URLSearchParams(op.formulario);
  if (metodo !== 'GET') {
    const t = await tokenCsrf();
    cabeceras[t.cabecera] = t.token;
  }
  let respuesta: Response;
  try {
    respuesta = await fetch(ruta, { method: metodo, headers: cabeceras, body, credentials: 'same-origin' });
  } catch {
    throw new ErrorApi(0, 'Sin conexión con el servidor. Revise la red e intente otra vez');
  }
  if (respuesta.status === 403 && metodo !== 'GET' && !reintento) {
    const copia = await respuesta.clone().json().catch(() => null);
    if (copia?.mensaje?.startsWith('La sesión cambió')) {
      olvidarCsrf();
      return enviar(metodo, ruta, op, true);
    }
  }
  return respuesta;
}

async function pedir<T>(metodo: string, ruta: string, op: Opciones = {}): Promise<T> {
  const respuesta = await enviar(metodo, ruta, op, false);
  if (!respuesta.ok) {
    const datos = await respuesta.json().catch(() => null);
    if (respuesta.status === 401 && !ruta.startsWith('/api/auth/')) alExpirar();
    throw new ErrorApi(respuesta.status, datos?.mensaje ?? (respuesta.status === 401
      ? 'Su sesión terminó. Vuelva a ingresar'
      : `La operación no se pudo completar (${respuesta.status})`));
  }
  return (respuesta.status === 204 ? undefined : await respuesta.json()) as T;
}

export const api = {
  /** Lectura silenciosa, usada para el refresco automático. */
  leer: <T>(ruta: string) => pedir<T>('GET', ruta),
  get: <T>(ruta: string) => ocupado(() => pedir<T>('GET', ruta)),
  post: <T>(ruta: string, cuerpo?: unknown) => ocupado(() => pedir<T>('POST', ruta, { cuerpo })),
  put: <T>(ruta: string, cuerpo: unknown) => ocupado(() => pedir<T>('PUT', ruta, { cuerpo })),
  patch: <T>(ruta: string, cuerpo: unknown) => ocupado(() => pedir<T>('PATCH', ruta, { cuerpo })),
  formulario: <T>(ruta: string, formulario: Record<string, string>) =>
    ocupado(() => pedir<T>('POST', ruta, { formulario })),
};

export const dinero = (n: number) => n.toFixed(2);

export const fechaHora = (iso: string) =>
  new Date(iso).toLocaleString('es-PE', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' });

/** Convierte "12,50" o "12.50" en número; null si no lo es. */
export function aNumero(texto: string): number | null {
  const limpio = texto.trim().replace(',', '.');
  return /^-?\d+(\.\d+)?$/.test(limpio) ? Number(limpio) : null;
}
