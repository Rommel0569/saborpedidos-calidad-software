import { api, EstadoPedido, Pedido } from '../api';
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
