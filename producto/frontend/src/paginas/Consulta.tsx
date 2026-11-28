import { FormEvent, useState } from 'react';
import { api, Cambio, dinero, fechaHora, Mesa, Pedido } from '../api';
import { Campo, Estado, Pagina, useAccion, useDatos, Vacio } from '../comun';

const ESTADOS = [['PENDIENTE', 'Pendiente'], ['EN_PREPARACION', 'En preparación'], ['LISTO', 'Listo'],
  ['ENTREGADO', 'Entregado'], ['CERRADO', 'Pagado y cerrado'], ['ANULADO', 'Anulado']];

export function Consulta() {
  const mesas = useDatos<Mesa[]>('/api/mesas');
  const [estado, setEstado] = useState('');
  const [mesaId, setMesaId] = useState('');
  const [ruta, setRuta] = useState('/api/pedidos');
  const pedidos = useDatos<Pedido[]>(ruta);
  const [historial, setHistorial] = useState<{ id: number; cambios: Cambio[] } | null>(null);
  const { ejecutar, trabajando } = useAccion();

  const buscar = (e: FormEvent) => {
    e.preventDefault();
    const q = new URLSearchParams();
    if (estado) q.set('estado', estado);
    if (mesaId) q.set('mesaId', mesaId);
    const nueva = q.size ? `/api/pedidos?${q}` : '/api/pedidos';
    setHistorial(null);
    if (nueva === ruta) void pedidos.recargar(); else setRuta(nueva);
  };

  const verHistorial = (id: number) => ejecutar(async () => {
    setHistorial({ id, cambios: await api.get<Cambio[]>(`/api/pedidos/${id}/historial`) });
  });

  return (
    <Pagina titulo="Pedidos" ayuda="Busque por estado o mesa y revise quién hizo cada cambio." listo={!!mesas.datos} fallo={mesas.fallo ?? pedidos.fallo}>
      <section className="bloque">
        <form id="form-consulta" className="fila" onSubmit={buscar}>
          <Campo etiqueta="Estado">
            <select id="filtro-estado" value={estado} onChange={(e) => setEstado(e.target.value)}>
              <option value="">Todos</option>
              {ESTADOS.map(([v, t]) => <option key={v} value={v}>{t}</option>)}
            </select>
          </Campo>
          <Campo etiqueta="Mesa">
            <select id="filtro-mesa" value={mesaId} onChange={(e) => setMesaId(e.target.value)}>
              <option value="">Todas</option>
              {mesas.datos?.map((m) => <option key={m.id} value={m.id}>Mesa {m.numero}</option>)}
            </select>
          </Campo>
          <button id="btn-buscar" type="submit" className="boton">Buscar</button>
        </form>
      </section>
      <div className="consulta">
        <section className="bloque">
          {!pedidos.datos ? <p className="cargando">Buscando…</p> : pedidos.datos.length === 0 ? <Vacio id="sin-resultados">Ningún pedido cumple esos filtros.</Vacio> : (
            <div className="desplazable">
              <table id="tabla-consulta">
                <thead><tr><th>Pedido</th><th>Mesa</th><th>Fecha</th><th>Estado</th><th className="num">Total</th><th><span className="oculto">Acciones</span></th></tr></thead>
                <tbody>
                  {pedidos.datos.slice(0, 200).map((p) => (
                    <tr key={p.id} id={`consulta-${p.id}`} className={historial?.id === p.id ? 'marcado' : undefined}>
                      <td>#{p.id}</td>
                      <td>{p.mesaNumero}</td>
                      <td>{fechaHora(p.fechaCreacion)}</td>
                      <td><Estado estado={p.estado} etiqueta={p.estadoEtiqueta} /></td>
                      <td className="num">S/ {dinero(p.total)}</td>
                      <td className="acciones">
                        <button type="button" id={`btn-historial-${p.id}`} className="boton chico claro" disabled={trabajando}
                          onClick={() => verHistorial(p.id)}>Ver historial</button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
              {pedidos.datos.length > 200 && <p className="nota">Se muestran los 200 más recientes. Use los filtros.</p>}
            </div>
          )}
        </section>
        {historial && (
          <aside className="bloque historial" aria-label={`Historial del pedido ${historial.id}`}>
            <h2>Historial del pedido #{historial.id}</h2>
            <ol id="tabla-historial">
              {historial.cambios.map((c, i) => (
                <li key={i}>
                  <b>{c.desde ? `${c.desde} a ${c.hasta}` : `Registrado como ${c.hasta}`}</b>
                  <span>{fechaHora(c.fecha)}, {c.usuario}</span>
                </li>
              ))}
            </ol>
          </aside>
        )}
      </div>
    </Pagina>
  );
}
