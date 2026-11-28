import { FormEvent, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { dinero, Evento, fechaHora, Ventas } from '../api';
import { Campo, Pagina, useDatos, Vacio } from '../comun';

function hoy() {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

export function Reportes() {
  const [parametros, setParametros] = useSearchParams();
  const desde = parametros.get('desde') ?? hoy();
  const hasta = parametros.get('hasta') ?? hoy();
  const [borrador, setBorrador] = useState({ desde, hasta });
  const filtro = new URLSearchParams({ desde, hasta }).toString();
  const ventas = useDatos<Ventas>(`/api/reportes/ventas?${filtro}`);
  const eventos = useDatos<Evento[]>('/api/auditoria');

  const consultar = (e: FormEvent) => {
    e.preventDefault();
    if (borrador.desde === desde && borrador.hasta === hasta) {
      void ventas.recargar();
      void eventos.recargar();
    } else {
      setParametros(borrador);
    }
  };

  return (
    <Pagina titulo="Reportes" ayuda="Ventas cobradas por fecha y registro de acciones del personal."
      listo={!!eventos.datos && (!!ventas.datos || !!ventas.fallo)} fallo={eventos.fallo}>
      <section className="bloque">
        <form id="form-reporte" className="fila" onSubmit={consultar}>
          <Campo etiqueta="Desde">
            <input id="desde" type="date" value={borrador.desde} onChange={(e) => setBorrador({ ...borrador, desde: e.target.value })} />
          </Campo>
          <Campo etiqueta="Hasta">
            <input id="hasta" type="date" value={borrador.hasta} onChange={(e) => setBorrador({ ...borrador, hasta: e.target.value })} />
          </Campo>
          <button id="btn-consultar" type="submit" className="boton">Consultar</button>
          <a id="btn-csv" className="boton claro" href={`/api/reportes/ventas/csv?${filtro}`} download>Exportar CSV</a>
        </form>
        {ventas.fallo && <p className="fallo" role="alert" id="error-reporte">{ventas.fallo}</p>}
        {ventas.datos && !ventas.fallo && (
          <>
            <dl className="cifras">
              <div><dt>Pedidos cobrados</dt><dd id="rep-cantidad">{ventas.datos.cantidadPedidos}</dd></div>
              <div><dt>Total de ventas</dt><dd id="rep-total">S/ {dinero(ventas.datos.totalVentas)}</dd></div>
              <div><dt>Promedio por pedido</dt><dd>S/ {dinero(ventas.datos.cantidadPedidos ? ventas.datos.totalVentas / ventas.datos.cantidadPedidos : 0)}</dd></div>
            </dl>
            {ventas.datos.pagos.length > 0 && (
              <div className="resumen">
                <section>
                  <h2>Por forma de pago</h2>
                  <table id="tabla-formas">
                    <thead><tr><th>Forma</th><th className="num">Cobros</th><th className="num">Total</th></tr></thead>
                    <tbody>
                      {ventas.datos.porForma.map((f) => (
                        <tr key={f.forma}><td>{f.forma}</td><td className="num">{f.cobros}</td><td className="num">S/ {dinero(f.total)}</td></tr>
                      ))}
                    </tbody>
                  </table>
                </section>
                <section>
                  <h2>Platos más vendidos</h2>
                  <table id="tabla-platos">
                    <thead><tr><th>Plato</th><th className="num">Unidades</th><th className="num">Importe</th></tr></thead>
                    <tbody>
                      {ventas.datos.masVendidos.map((p) => (
                        <tr key={p.nombre}><td>{p.nombre}</td><td className="num">{p.cantidad}</td><td className="num">S/ {dinero(p.importe)}</td></tr>
                      ))}
                    </tbody>
                  </table>
                </section>
              </div>
            )}
            {ventas.datos.pagos.length === 0 ? <Vacio>No hay ventas cobradas en estas fechas.</Vacio> : (
              <div className="desplazable">
                <table id="tabla-ventas">
                  <thead><tr><th>Fecha</th><th>Pedido</th><th>Cajero</th><th>Forma</th><th className="num">Total</th></tr></thead>
                  <tbody>
                    {ventas.datos.pagos.map((p) => (
                      <tr key={p.id}><td>{fechaHora(p.fecha)}</td><td>#{p.pedidoId}</td><td>{p.cajero}</td>
                        <td>{p.forma}{p.referencia && ` (${p.referencia})`}</td><td className="num">S/ {dinero(p.total)}</td></tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </>
        )}
      </section>
      <section className="bloque">
        <h2>Auditoría: últimos 50 eventos</h2>
        <div className="desplazable">
          <table id="tabla-auditoria">
            <thead><tr><th>Fecha</th><th>Usuario</th><th>Acción</th><th>Sobre</th><th>Resultado</th></tr></thead>
            <tbody>
              {eventos.datos?.map((e) => (
                <tr key={e.id}>
                  <td>{fechaHora(e.fecha)}</td><td>{e.usuario}</td><td>{e.accion}</td>
                  <td>{e.entidad}{e.entidadId ? ` #${e.entidadId}` : ''}</td><td>{e.resultado}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </Pagina>
  );
}
