import { FormEvent, useState } from 'react';
import { aNumero, api, dinero, Pedido } from '../api';
import { Comanda, Pagina, useAccion, useDatos, Vacio } from '../comun';

export function Caja() {
  const { datos, fallo, recargar } = useDatos<Pedido[]>('/api/pedidos?estados=ENTREGADO', 5000);
  const [vuelto, setVuelto] = useState<{ pedido: number; monto: number } | null>(null);

  return (
    <Pagina titulo="Caja" ayuda="Pedidos entregados, pendientes de cobro en efectivo." listo={!!datos} fallo={fallo}>
      {vuelto && (
        <p className="vuelto" id="msg-cambio" role="status">Cambio a entregar: S/ {dinero(vuelto.monto)}</p>
      )}
      {datos?.length === 0 && <Vacio id="sin-pedidos">No hay pedidos entregados pendientes de cobro.</Vacio>}
      <div id="tabla-caja" className="tickets">
        {datos?.map((p) => <Cobro key={p.id} pedido={p} recargar={recargar} alCobrar={setVuelto} />)}
      </div>
    </Pagina>
  );
}

function Cobro({ pedido, recargar, alCobrar }: {
  pedido: Pedido; recargar: () => Promise<void>; alCobrar: (v: { pedido: number; monto: number } | null) => void;
}) {
  const [monto, setMonto] = useState('');
  const { ejecutar, trabajando } = useAccion();
  const recibido = aNumero(monto);
  const cambio = recibido === null ? null : Math.round(recibido * 100 - pedido.total * 100) / 100;
  const sugerencias = [...new Set([pedido.total, ...[10, 20, 50, 100, 200].filter((b) => b > pedido.total)])].slice(0, 4);

  const cobrar = (e: FormEvent) => {
    e.preventDefault();
    void ejecutar(async () => {
      alCobrar(null);
      if (recibido === null) throw new Error('El monto recibido no es un número válido');
      try {
        const pago = await api.post<{ cambio: number }>(`/api/pedidos/${pedido.id}/pagos`, { monto: recibido });
        alCobrar({ pedido: pedido.id, monto: pago.cambio });
      } finally {
        await recargar();
      }
      return `Pedido #${pedido.id} cobrado y cerrado. Mesa liberada`;
    });
  };

  return (
    <Comanda pedido={pedido} precios>
      <p className="suma"><span>Total</span><strong>S/ <span id={`total-${pedido.id}`}>{dinero(pedido.total)}</span></strong></p>
      <form className="cobro" onSubmit={cobrar} noValidate>
        <label className="campo">
          <span>Monto recibido</span>
          <input id={`recibido-${pedido.id}`} inputMode="decimal" placeholder="0.00" autoComplete="off"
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
        <button type="submit" id={`btn-cobrar-${pedido.id}`} className="boton grande" disabled={trabajando}>Cobrar y cerrar</button>
      </form>
    </Comanda>
  );
}
