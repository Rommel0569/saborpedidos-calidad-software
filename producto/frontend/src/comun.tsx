import { createContext, ReactNode, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react';
import { api, ErrorApi, EstadoPedido, Linea, ocupado, Pedido, dinero } from './api';

// ------------------------------------------------------------------ avisos

type Aviso = { tipo: 'ok' | 'error'; texto: string; n: number } | null;

interface Avisos {
  exito: (texto: string) => void;
  error: (e: unknown) => void;
  limpiar: () => void;
}

const ContextoAvisos = createContext<Avisos>(null!);
export const useAvisos = () => useContext(ContextoAvisos);

export function ProveedorAvisos({ children }: { children: ReactNode }) {
  const [aviso, setAviso] = useState<Aviso>(null);
  const n = useRef(0);
  const valor = useMemo<Avisos>(() => ({
    exito: (texto) => setAviso({ tipo: 'ok', texto, n: ++n.current }),
    error: (e) => setAviso({ tipo: 'error', texto: e instanceof Error ? e.message : String(e), n: ++n.current }),
    limpiar: () => setAviso(null),
  }), []);

  useEffect(() => {
    if (aviso?.tipo !== 'ok') return;
    const t = setTimeout(() => setAviso(null), 8000);
    return () => clearTimeout(t);
  }, [aviso]);

  return (
    <ContextoAvisos.Provider value={valor}>
      {children}
      <div className="avisos" aria-live="polite">
        {aviso && (
          <div key={aviso.n} className={`aviso ${aviso.tipo}`} role={aviso.tipo === 'error' ? 'alert' : 'status'}>
            <span id={`msg-${aviso.tipo}`}>{aviso.texto}</span>
            <button type="button" className="cerrar" onClick={() => setAviso(null)} aria-label="Cerrar aviso">×</button>
          </div>
        )}
      </div>
    </ContextoAvisos.Provider>
  );
}

/**
 * Ejecuta una operación del usuario: limpia el aviso anterior, muestra el resultado o el error
 * y evita que se envíe dos veces mientras está en curso.
 */
export function useAccion() {
  const avisos = useAvisos();
  const enCurso = useRef(false);
  const [trabajando, setTrabajando] = useState(false);
  const ejecutar = useCallback(async (operacion: () => Promise<string | void>) => {
    if (enCurso.current) return false;
    enCurso.current = true;
    setTrabajando(true);
    avisos.limpiar();
    return ocupado(async () => {
      try {
        const mensaje = await operacion();
        if (mensaje) avisos.exito(mensaje);
        return true;
      } catch (e) {
        avisos.error(e);
        return false;
      } finally {
        enCurso.current = false;
        setTrabajando(false);
      }
    });
  }, [avisos]);
  return { ejecutar, trabajando };
}

// ------------------------------------------------------------------ datos

/** Carga datos al entrar y, si se pide, los refresca solo cada cierto tiempo. */
export function useDatos<T>(ruta: string, cadaMs?: number) {
  const [datos, setDatos] = useState<T | null>(null);
  const [fallo, setFallo] = useState<string | null>(null);
  const rutaActual = useRef(ruta);
  rutaActual.current = ruta;

  const recargar = useCallback(async () => {
    const pedida = rutaActual.current;
    try {
      const nuevos = await api.get<T>(pedida);
      if (pedida === rutaActual.current) { setDatos(nuevos); setFallo(null); }
    } catch (e) {
      if (pedida === rutaActual.current) setFallo(e instanceof ErrorApi ? e.message : String(e));
    }
  }, []);

  useEffect(() => {
    setDatos(null);
    void recargar();
    if (!cadaMs) return;
    const t = setInterval(() => {
      const pedida = rutaActual.current;
      api.leer<T>(pedida)
        .then((nuevos) => { if (pedida === rutaActual.current) { setDatos(nuevos); setFallo(null); } })
        .catch((e) => setFallo(e.message));
    }, cadaMs);
    return () => clearInterval(t);
  }, [ruta, cadaMs, recargar]);

  return { datos, fallo, recargar };
}

// ------------------------------------------------------------------ piezas

export function Pagina({ titulo, idTitulo, ayuda, listo, fallo, acciones, children }: {
  idTitulo?: string; titulo: string; ayuda?: string; listo: boolean; fallo?: string | null; acciones?: ReactNode; children: ReactNode;
}) {
  useEffect(() => { document.title = `${titulo} | SaborPedidos`; }, [titulo]);
  return (
    <main className="pagina" data-listo={listo || fallo ? 'true' : 'false'}>
      <header className="cabecera">
        <div>
          <h1 id={idTitulo}>{titulo}</h1>
          {ayuda && <p>{ayuda}</p>}
        </div>
        {acciones}
      </header>
      {fallo && <p className="fallo" role="alert">{fallo}</p>}
      {listo ? children : !fallo && <p className="cargando">Cargando…</p>}
    </main>
  );
}

export function Estado({ estado, etiqueta, id }: { estado: EstadoPedido; etiqueta: string; id?: string }) {
  return <span id={id} className={`badge ${estado}`}>{etiqueta}</span>;
}

export function Lineas({ items, precios }: { items: Linea[]; precios?: boolean }) {
  return (
    <>
      {items.map((l, i) => (
        <li key={i}>
          <b>{l.cantidad}</b>
          <span>{l.producto}{l.nota && <i className="nota-plato">{l.nota}</i>}</span>
          {precios && <em>{dinero(l.subtotal)}</em>}
        </li>
      ))}
    </>
  );
}

/** El ticket de papel que comparten sala, cocina y caja. */
export function Comanda({ pedido, precios = false, children }: { pedido: Pedido; precios?: boolean; children?: ReactNode }) {
  return (
    <article className={`comanda ${pedido.estado}`} id={`pedido-${pedido.id}`}>
      <header>
        <strong className="mesa-ticket">Mesa {pedido.mesaNumero}</strong>
        <Estado id={`estado-${pedido.id}`} estado={pedido.estado} etiqueta={pedido.estadoEtiqueta} />
      </header>
      <p className="detalle-ticket">
        Pedido #{pedido.id}, hace {pedido.minutos} min, {pedido.mesero}
      </p>
      <ul className="lineas">
        <Lineas items={pedido.items} precios={precios} />
      </ul>
      {children}
    </article>
  );
}

export function Vacio({ id, children }: { id?: string; children: ReactNode }) {
  return <p className="vacio" id={id}>{children}</p>;
}

export function Dialogo({ titulo, alCerrar, children }: { titulo: string; alCerrar: () => void; children: ReactNode }) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => { ref.current?.showModal(); }, []);
  return (
    <dialog ref={ref} className="dialogo" onClose={alCerrar} aria-label={titulo}>
      <h2>{titulo}</h2>
      {children}
    </dialog>
  );
}

export function Campo({ etiqueta, children }: { etiqueta: string; children: ReactNode }) {
  return (
    <label className="campo">
      <span>{etiqueta}</span>
      {children}
    </label>
  );
}
