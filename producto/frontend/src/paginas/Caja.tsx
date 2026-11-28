import { FormEvent, useState } from 'react';
import { aNumero, api, dinero, Pedido } from '../api';
import { Lineas, Pagina, useAccion, useDatos, Vacio } from '../comun';

type Forma = 'EFECTIVO' | 'YAPE';
interface Vuelto { mesa: number; monto: number }

export function Caja() {
  const { datos, fallo, recargar } = useDatos<Pedido[]>('/api/pedidos?estados=PENDIENTE,EN_PREPARACION,LISTO,ENTREGADO', 5000);
  const [vuelto, setVuelto] = useState<Vuelto | null>(null);

  // una cuenta por mesa; aparece cuando ya se entregó algo
  const porMesa = new Map<number, Pedido[]>();
  datos?.forEach((p) => porMesa.set(p.mesaNumero, [...(porMesa.get(p.mesaNumero) ?? []), p]));
  const cuentas = [...porMesa].filter(([, pedidos]) => pedidos.some((p) => p.estado === 'ENTREGADO')).sort(([a], [b]) => a - b);

  return (
    <Pagina titulo="Caja" ayuda="Una cuenta por mesa, con todo lo que pidió." listo={!!datos} fallo={fallo}>
      {vuelto && vuelto.monto > 0 && (
        <p className="vuelto" id="msg-cambio" role="status">Cambio a entregar: S/ {dinero(vuelto.monto)}</p>
      )}
      {datos && cuentas.length === 0 && <Vacio id="sin-pedidos">No hay mesas con pedidos entregados por cobrar.</Vacio>}
      <div id="tabla-caja" className="tickets">
        {cuentas.map(([numero, pedidos]) => <Cuenta key={numero} numero={numero} pedidos={pedidos} recargar={recargar} alCobrar={setVuelto} />)}
      </div>
    </Pagina>
  );
}

function Cuenta({ numero, pedidos, recargar, alCobrar }: {
  numero: number; pedidos: Pedido[]; recargar: () => Promise<void>; alCobrar: (v: Vuelto | null) => void;
}) {
  const [forma, setForma] = useState<Forma>('EFECTIVO');
  const [monto, setMonto] = useState('');
  const [operacion, setOperacion] = useState('');
  const { ejecutar, trabajando } = useAccion();
  const total = pedidos.reduce((s, p) => s + Math.round(p.total * 100), 0) / 100;
  const porEntregar = pedidos.filter((p) => p.estado !== 'ENTREGADO').length;
  const recibido = forma === 'YAPE' ? total : aNumero(monto);
  const cambio = recibido === null ? null : Math.round(recibido * 100 - total * 100) / 100;
  const sugerencias = [...new Set([total, ...[10, 20, 50, 100, 200].filter((b) => b > total)])].slice(0, 4);

  const cobrar = (e: FormEvent) => {
    e.preventDefault();
    void ejecutar(async () => {
      alCobrar(null);
      if (recibido === null) throw new Error('El monto recibido no es un número válido');
      try {
        const cuenta = await api.post<{ cambio: number }>(`/api/mesas/${pedidos[0].mesaId}/cobro`,
          { monto: recibido, forma, referencia: forma === 'YAPE' ? operacion : null });
        alCobrar({ mesa: numero, monto: cuenta.cambio });
      } finally {
        await recargar();
      }
      return `Mesa ${numero} cobrada y liberada`;
    });
  };

  return (
    <article className="comanda ENTREGADO" id={`cuenta-${numero}`}>
      <header><strong className="mesa-ticket">Mesa {numero}</strong></header>
      {pedidos.map((p) => (
        <section key={p.id} className="ronda" id={`pedido-${p.id}`}>
          <p className="detalle-ticket">Pedido #{p.id}, {p.estadoEtiqueta.toLowerCase()}</p>
          <ul className="lineas"><Lineas items={p.items} precios /></ul>
        </section>
      ))}
      <p className="suma"><span>Total</span><strong>S/ <span id={`total-${numero}`}>{dinero(total)}</span></strong></p>
      {porEntregar > 0 ? (
        <p className="espera" id={`espera-${numero}`}>
          {porEntregar === 1 ? 'Falta entregar 1 pedido' : `Faltan entregar ${porEntregar} pedidos`}. Podrá cobrar cuando llegue a la mesa.
        </p>
      ) : (
        <form className="cobro" onSubmit={cobrar} noValidate>
          <fieldset className="formas">
            <legend>Forma de pago</legend>
            {(['EFECTIVO', 'YAPE'] as Forma[]).map((f) => (
              <label key={f} className={forma === f ? 'activa' : undefined}>
                <input type="radio" name={`forma-${numero}`} id={`forma-${f.toLowerCase()}-${numero}`} checked={forma === f}
                  onChange={() => setForma(f)} />
                {f === 'YAPE' ? 'Yape' : 'Efectivo'}
              </label>
            ))}
          </fieldset>
          {forma === 'EFECTIVO' ? (
            <>
              <label className="campo">
                <span>Monto recibido</span>
                <input id={`recibido-${numero}`} inputMode="decimal" placeholder="0.00" autoComplete="off"
                  value={monto} onChange={(e) => setMonto(e.target.value)} />
              </label>
              <div className="billetes">
                {sugerencias.map((s, i) => (
                  <button type="button" key={s} onClick={() => setMonto(dinero(s))}>{i === 0 ? 'Exacto' : `S/ ${s}`}</button>
                ))}
              </div>
              <p className={`previa ${cambio === null ? 'sin-monto' : cambio < 0 ? 'falta' : ''}`}>
                {cambio === null ? 'Ingrese el monto para ver el cambio' : cambio < 0 ? `Faltan S/ ${dinero(-cambio)}` : `Cambio: S/ ${dinero(cambio)}`}
              </p>
            </>
          ) : (
            <>
              <label className="campo">
                <span>Número de operación</span>
                <input id={`operacion-${numero}`} inputMode="numeric" autoComplete="off" maxLength={12}
                  value={operacion} onChange={(e) => setOperacion(e.target.value)} />
              </label>
              <p className="previa sin-monto">Confirme en el teléfono del local que llegaron S/ {dinero(total)} antes de cerrar.</p>
            </>
          )}
          <button type="submit" id={`btn-cobrar-${numero}`} className="boton grande" disabled={trabajando}>Cobrar y cerrar</button>
        </form>
      )}
    </article>
  );
}
