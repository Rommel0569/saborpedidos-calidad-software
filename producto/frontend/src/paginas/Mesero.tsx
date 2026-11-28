import { FormEvent, useEffect, useMemo, useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { api, dinero, EstadoPedido, Mesa, Pedido, Producto } from '../api';
import { Comanda, Pagina, useAccion, useAvisos, useDatos, Vacio } from '../comun';

const EN_CURSO = '/api/pedidos?estados=PENDIENTE,EN_PREPARACION,LISTO,ENTREGADO';

export function Mesas() {
  const mesas = useDatos<Mesa[]>('/api/mesas', 5000);
  const pedidos = useDatos<Pedido[]>(EN_CURSO, 5000);
  const { ejecutar, trabajando } = useAccion();

  const cambiar = (p: Pedido, estado: EstadoPedido, mensaje: string) => ejecutar(async () => {
    try {
      await api.patch(`/api/pedidos/${p.id}/estado`, { estado });
    } finally {
      await Promise.all([mesas.recargar(), pedidos.recargar()]);
    }
    return mensaje;
  });

  const listos = pedidos.datos?.filter((p) => p.estado === 'LISTO').length ?? 0;
  const cuentaDe = (mesaId: number) =>
    (pedidos.datos?.filter((p) => p.mesaId === mesaId).reduce((s, p) => s + Math.round(p.total * 100), 0) ?? 0) / 100;

  return (
    <Pagina titulo="Mesas" ayuda="Tome el pedido en una mesa libre o agregue platos a una mesa ocupada."
      listo={!!mesas.datos && !!pedidos.datos} fallo={mesas.fallo ?? pedidos.fallo}
      acciones={listos > 0 && <p className="llamada" role="status">{listos === 1 ? '1 pedido listo' : `${listos} pedidos listos`} para entregar</p>}>
      <div className="salon">
        <ul id="mesas" className="mesas">
          {mesas.datos?.map((m) => (
            <li key={m.id} id={`mesa-${m.numero}`} className={`mesa ${m.estado}`}>
              <span className="numero"><small>Mesa</small>{m.numero}</span>
              <span id={`estado-mesa-${m.numero}`} className="situacion">{m.estado === 'LIBRE' ? 'Libre' : 'Ocupada'}</span>
              {m.estado === 'LIBRE' ? (
                <Link id={`btn-nuevo-${m.numero}`} className="boton chico" to={`/mesero/nuevo?mesaId=${m.id}`}>Tomar pedido</Link>
              ) : (
                <>
                  <span className="cuenta-mesa" id={`cuenta-mesa-${m.numero}`}>S/ {dinero(cuentaDe(m.id))}</span>
                  <Link id={`btn-agregar-${m.numero}`} className="boton chico sobre-oscuro" to={`/mesero/nuevo?mesaId=${m.id}&adicional=1`}>Agregar</Link>
                </>
              )}
            </li>
          ))}
        </ul>
        <section aria-labelledby="titulo-curso">
          <h2 id="titulo-curso">Pedidos en curso</h2>
          {pedidos.datos?.length === 0 && <Vacio id="sin-pedidos">No hay pedidos abiertos. Elija una mesa libre para empezar.</Vacio>}
          <div id="tabla-pedidos" className="tickets columna">
            {pedidos.datos?.map((p) => (
              <Comanda key={p.id} pedido={p} precios>
                <footer>
                  <strong className="total">S/ {dinero(p.total)}</strong>
                  {p.estado === 'LISTO' && (
                    <button type="button" className="boton chico" id={`btn-entregar-${p.id}`} disabled={trabajando}
                      onClick={() => cambiar(p, 'ENTREGADO', `Pedido #${p.id} entregado`)}>Confirmar entrega</button>
                  )}
                  {p.estado === 'PENDIENTE' && (
                    <button type="button" className="boton chico peligro" id={`btn-anular-${p.id}`} disabled={trabajando}
                      onClick={() => cambiar(p, 'ANULADO', `Pedido #${p.id} anulado. Mesa liberada`)}>Anular pedido</button>
                  )}
                </footer>
              </Comanda>
            ))}
          </div>
        </section>
      </div>
    </Pagina>
  );
}

function claveNueva() {
  // randomUUID solo existe en https o localhost; esto funciona también por IP en la red local
  return Array.from(crypto.getRandomValues(new Uint8Array(16)), (b) => b.toString(16).padStart(2, '0')).join('');
}

export function NuevoPedido() {
  const [parametros] = useSearchParams();
  const mesaId = Number(parametros.get('mesaId'));
  const adicional = parametros.get('adicional') === '1';
  const mesas = useDatos<Mesa[]>('/api/mesas');
  const menu = useDatos<Producto[]>('/api/productos');
  const [cantidades, setCantidades] = useState<Record<number, string>>({});
  const [notas, setNotas] = useState<Record<number, string>>({});
  const [clave] = useState(claveNueva);
  const { ejecutar, trabajando } = useAccion();
  const avisos = useAvisos();
  const navegar = useNavigate();
  const [enviado, setEnviado] = useState(false);
  const mesa = mesas.datos?.find((m) => m.id === mesaId);
  const esperado = adicional ? 'OCUPADA' : 'LIBRE';

  useEffect(() => {
    if (!enviado && mesas.datos && (!mesa || mesa.estado !== esperado)) {
      avisos.error('La mesa seleccionada no está disponible');
      navegar('/mesero', { replace: true });
    }
  }, [mesas.datos, mesa, esperado, enviado, avisos, navegar]);

  const categorias = useMemo(() => {
    const grupos = new Map<string, Producto[]>();
    menu.datos?.forEach((p) => grupos.set(p.categoria, [...(grupos.get(p.categoria) ?? []), p]));
    return [...grupos];
  }, [menu.datos]);

  const entero = (id: number) => (/^\d+$/.test(cantidades[id]?.trim() ?? '') ? Number(cantidades[id]) : 0);
  const elegidos = menu.datos?.filter((p) => entero(p.id) > 0) ?? [];
  // se suma en céntimos para no arrastrar errores de punto flotante; el total oficial lo calcula el servidor
  const total = elegidos.reduce((s, p) => s + Math.round(p.precio * 100) * entero(p.id), 0) / 100;

  const poner = (id: number, valor: string) => setCantidades((c) => ({ ...c, [id]: valor }));
  const sumar = (id: number, paso: number) => {
    const nuevo = Math.min(50, Math.max(0, entero(id) + paso));
    poner(id, nuevo ? String(nuevo) : '');
  };

  const confirmar = (e: FormEvent) => {
    e.preventDefault();
    void ejecutar(async () => {
      const items: { productoId: number; cantidad: number; nota?: string }[] = [];
      for (const [id, texto] of Object.entries(cantidades)) {
        if (!texto.trim()) continue;
        if (!/^-?\d+$/.test(texto.trim()) || Math.abs(Number(texto)) > 1_000_000) throw new Error('Las cantidades deben ser números enteros');
        if (Number(texto) !== 0) items.push({ productoId: Number(id), cantidad: Number(texto), nota: notas[Number(id)] });
      }
      const p = await api.post<Pedido>('/api/pedidos', { mesaId, items, claveOperacion: clave, adicional });
      setEnviado(true);
      navegar('/mesero');
      return `Pedido #${p.id} registrado. Total S/ ${dinero(p.total)}`;
    });
  };

  return (
    <Pagina idTitulo="titulo-pedido" titulo={mesa ? `${adicional ? 'Agregar a la' : 'Nuevo pedido,'} mesa ${mesa.numero}` : 'Nuevo pedido'}
      ayuda={adicional ? 'Lo nuevo llega a cocina como otra comanda y se suma a la cuenta de la mesa.' : 'Indique cuántas unidades de cada plato.'}
      listo={!!mesa && !!menu.datos} fallo={mesas.fallo ?? menu.fallo}>
      <form id="form-pedido" className="toma" onSubmit={confirmar} noValidate>
        <div className="carta">
          {categorias.map(([categoria, productos]) => (
            <section key={categoria}>
              <h2>{categoria}</h2>
              <ul>
                {productos.map((p) => (
                  <li key={p.id} className={p.agotado ? 'agotado' : entero(p.id) > 0 ? 'elegido' : undefined}>
                    <label htmlFor={`cantidad-${p.id}`}>
                      <span>{p.nombre}</span>
                      <em>S/ {dinero(p.precio)}</em>
                    </label>
                    {p.agotado ? <span className="badge inactivo" id={`agotado-${p.id}`}>Agotado</span> : (
                      <div className="contador">
                        <button type="button" onClick={() => sumar(p.id, -1)} aria-label={`Quitar ${p.nombre}`}>−</button>
                        <input id={`cantidad-${p.id}`} inputMode="numeric" placeholder="0" autoComplete="off"
                          value={cantidades[p.id] ?? ''} onChange={(e) => poner(p.id, e.target.value)} />
                        <button type="button" onClick={() => sumar(p.id, 1)} aria-label={`Agregar ${p.nombre}`}>+</button>
                      </div>
                    )}
                    {entero(p.id) > 0 && (
                      <input id={`nota-${p.id}`} className="indicacion" maxLength={120} autoComplete="off"
                        placeholder="Indicación para cocina: sin ají, término medio…" aria-label={`Indicación para ${p.nombre}`}
                        value={notas[p.id] ?? ''} onChange={(e) => setNotas((n) => ({ ...n, [p.id]: e.target.value }))} />
                    )}
                  </li>
                ))}
              </ul>
            </section>
          ))}
        </div>
        <aside className="comanda borrador" aria-label="Resumen del pedido">
          <header><strong className="mesa-ticket">Mesa {mesa?.numero}</strong></header>
          {elegidos.length === 0 ? <Vacio>Aún no hay platos en la comanda.</Vacio> : (
            <ul className="lineas">
              {elegidos.map((p) => (
                <li key={p.id}><b>{entero(p.id)}</b><span>{p.nombre}{notas[p.id]?.trim() && <i className="nota-plato">{notas[p.id]}</i>}</span><em>{dinero(p.precio * entero(p.id))}</em></li>
              ))}
            </ul>
          )}
          <p className="suma"><span>Total</span><strong id="total-borrador">S/ {dinero(total)}</strong></p>
          <button id="btn-confirmar" type="submit" className="boton grande" disabled={trabajando}>Confirmar pedido</button>
          <Link id="btn-cancelar" className="boton claro grande" to="/mesero">Cancelar</Link>
        </aside>
      </form>
    </Pagina>
  );
}
