import { api, EstadoPedido, Pedido, Producto } from '../api';
import { Comanda, Pagina, useAccion, useDatos, Vacio } from '../comun';

const CARRILES: { estado: EstadoPedido; titulo: string; vacio: string; boton: string; destino: EstadoPedido; texto: string; resultado: string }[] = [
  { estado: 'PENDIENTE', titulo: 'Por preparar', vacio: 'Nada en espera.', boton: 'iniciar', destino: 'EN_PREPARACION', texto: 'Iniciar preparación', resultado: 'En preparación' },
  { estado: 'EN_PREPARACION', titulo: 'En el fuego', vacio: 'Ningún plato en preparación.', boton: 'listo', destino: 'LISTO', texto: 'Marcar listo', resultado: 'Listo' },
];

export function Cocina() {
  const { datos, fallo, recargar } = useDatos<Pedido[]>('/api/pedidos?estados=PENDIENTE,EN_PREPARACION', 4000);
  const { ejecutar, trabajando } = useAccion();

  const avanzar = (p: Pedido, destino: EstadoPedido, etiqueta: string) => ejecutar(async () => {
    try {
      await api.patch(`/api/pedidos/${p.id}/estado`, { estado: destino });
    } finally {
      await recargar();
    }
    return `Pedido #${p.id} actualizado a ${etiqueta}`;
  });

  return (
    <Pagina titulo="Cocina" ayuda="Las comandas llegan en orden. La lista se actualiza sola." listo={!!datos} fallo={fallo}>
      <Agotados />
      {datos?.length === 0 && <Vacio id="sin-pedidos">No hay pedidos por preparar.</Vacio>}
      <div id="tabla-cocina" className="pase">
        {CARRILES.map((c) => {
          const lista = datos?.filter((p) => p.estado === c.estado) ?? [];
          return (
            <section key={c.estado} aria-label={c.titulo}>
              <h2>{c.titulo} <span className="cuenta">{lista.length}</span></h2>
              <div className="riel" />
              {lista.length === 0 && <Vacio>{c.vacio}</Vacio>}
              <div className="tickets">
                {lista.map((p) => (
                  <Comanda key={p.id} pedido={p}>
                    <footer>
                      <button type="button" id={`btn-${c.boton}-${p.id}`} className="boton grande" disabled={trabajando}
                        onClick={() => avanzar(p, c.destino, c.resultado)}>{c.texto}</button>
                    </footer>
                  </Comanda>
                ))}
              </div>
            </section>
          );
        })}
      </div>
    </Pagina>
  );
}

/** Lo que cocina marca aquí deja de poder pedirse en sala. */
function Agotados() {
  const { datos, recargar } = useDatos<Producto[]>('/api/productos', 15000);
  const { ejecutar, trabajando } = useAccion();
  const cuantos = datos?.filter((p) => p.agotado).length ?? 0;

  const cambiar = (p: Producto) => ejecutar(async () => {
    await api.patch(`/api/productos/${p.id}/agotado`, { agotado: !p.agotado });
    await recargar();
    return p.agotado ? `${p.nombre} vuelve a estar disponible` : `${p.nombre} marcado como agotado`;
  });

  return (
    <details className="bloque agotados" id="panel-agotados">
      <summary id="btn-agotados">Platos agotados {cuantos > 0 && <span className="badge inactivo">{cuantos}</span>}</summary>
      <ul>
        {datos?.map((p) => (
          <li key={p.id}>
            <span>{p.nombre}</span>
            <button type="button" id={`btn-agotado-${p.id}`} className={`boton chico ${p.agotado ? '' : 'claro'}`} disabled={trabajando}
              onClick={() => cambiar(p)}>{p.agotado ? 'Volver a ofrecer' : 'Se acabó'}</button>
          </li>
        ))}
      </ul>
    </details>
  );
}
