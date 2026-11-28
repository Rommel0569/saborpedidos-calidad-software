import { FormEvent, useState } from 'react';
import { aNumero, api, Categoria, dinero, Mesa, Producto } from '../api';
import { Campo, Dialogo, Pagina, useAccion, useDatos, Vacio } from '../comun';

interface Borrador { nombre: string; precio: string; categoria: string }
const VACIO: Borrador = { nombre: '', precio: '', categoria: '' };

function aCuerpo(b: Borrador) {
  const precio = aNumero(b.precio);
  if (precio === null) throw new Error('El precio no es un número válido');
  return { nombre: b.nombre, precio, categoria: b.categoria };
}

function CamposProducto({ prefijo, valor, cambiar, categorias }: {
  prefijo: string; valor: Borrador; cambiar: (b: Borrador) => void; categorias: Categoria[];
}) {
  return (
    <>
      <Campo etiqueta="Nombre">
        <input id={`${prefijo}nombre`} value={valor.nombre} maxLength={80} onChange={(e) => cambiar({ ...valor, nombre: e.target.value })} />
      </Campo>
      <Campo etiqueta="Precio (S/)">
        <input id={`${prefijo}precio`} inputMode="decimal" className="corto" value={valor.precio}
          onChange={(e) => cambiar({ ...valor, precio: e.target.value })} />
      </Campo>
      <Campo etiqueta="Categoría">
        <select id={`${prefijo}categoria`} value={valor.categoria} onChange={(e) => cambiar({ ...valor, categoria: e.target.value })}>
          <option value="">Elegir…</option>
          {categorias.filter((c) => c.activa || c.nombre === valor.categoria).map((c) => <option key={c.id}>{c.nombre}</option>)}
        </select>
      </Campo>
    </>
  );
}

export function CartaYMesas() {
  const productos = useDatos<Producto[]>('/api/productos/todos');
  const categorias = useDatos<Categoria[]>('/api/categorias');
  const mesas = useDatos<Mesa[]>('/api/mesas');
  const [nuevo, setNuevo] = useState(VACIO);
  const [edicion, setEdicion] = useState<(Borrador & { id: number }) | null>(null);
  const [numero, setNumero] = useState('');
  const { ejecutar, trabajando } = useAccion();

  const crear = (e: FormEvent) => {
    e.preventDefault();
    void ejecutar(async () => {
      await api.post('/api/productos', aCuerpo(nuevo));
      setNuevo(VACIO);
      await productos.recargar();
      return 'Producto creado';
    });
  };

  const guardar = (e: FormEvent) => {
    e.preventDefault();
    void ejecutar(async () => {
      await api.put(`/api/productos/${edicion!.id}`, aCuerpo(edicion!));
      setEdicion(null);
      await productos.recargar();
      return 'Producto actualizado';
    });
  };

  const alternar = (p: Producto) => ejecutar(async () => {
    await api.patch(`/api/productos/${p.id}/activo`, { activo: !p.activo });
    await productos.recargar();
    return 'Producto actualizado';
  });

  const crearMesa = (e: FormEvent) => {
    e.preventDefault();
    void ejecutar(async () => {
      if (!/^-?\d{1,6}$/.test(numero.trim())) throw new Error('El número de mesa debe ser positivo');
      await api.post('/api/mesas', { numero: Number(numero) });
      setNumero('');
      await mesas.recargar();
      return `Mesa ${Number(numero)} creada`;
    });
  };

  return (
    <Pagina titulo="Carta y mesas" ayuda="Precios, disponibilidad de los platos y mesas del salón."
      listo={!!productos.datos && !!categorias.datos && !!mesas.datos} fallo={productos.fallo ?? categorias.fallo ?? mesas.fallo}>
      <section className="bloque">
        <h2>Nuevo producto</h2>
        <form id="form-producto" className="fila" onSubmit={crear} noValidate>
          <CamposProducto prefijo="" valor={nuevo} cambiar={setNuevo} categorias={categorias.datos ?? []} />
          <button id="btn-guardar-producto" type="submit" className="boton" disabled={trabajando}>Guardar producto</button>
        </form>
      </section>
      <section className="bloque">
        <h2>Productos</h2>
        <div className="desplazable">
          <table id="tabla-productos">
            <thead><tr><th>Producto</th><th>Categoría</th><th className="num">Precio</th><th>Estado</th><th><span className="oculto">Acciones</span></th></tr></thead>
            <tbody>
              {productos.datos?.map((p) => (
                <tr key={p.id} id={`producto-${p.id}`} className={p.activo ? undefined : 'apagado'}>
                  <td>{p.nombre}</td>
                  <td>{p.categoria}</td>
                  <td className="num">S/ {dinero(p.precio)}</td>
                  <td><span className={`badge ${p.activo ? 'activo' : 'inactivo'}`}>{p.activo ? 'Activo' : 'Inactivo'}</span></td>
                  <td className="acciones">
                    <button type="button" id={`btn-editar-${p.id}`} className="boton chico claro"
                      onClick={() => setEdicion({ id: p.id, nombre: p.nombre, precio: dinero(p.precio), categoria: p.categoria })}>Editar</button>
                    <button type="button" id={`btn-toggle-${p.id}`} className="boton chico claro" disabled={trabajando}
                      onClick={() => alternar(p)}>{p.activo ? 'Desactivar' : 'Activar'}</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
      <section className="bloque">
        <h2>Mesas</h2>
        <form id="form-mesa" className="fila" onSubmit={crearMesa} noValidate>
          <Campo etiqueta="Número de mesa">
            <input id="numero" inputMode="numeric" className="corto" value={numero} onChange={(e) => setNumero(e.target.value)} />
          </Campo>
          <button id="btn-crear-mesa" type="submit" className="boton" disabled={trabajando}>Crear mesa</button>
        </form>
        <ul className="fichas">
          {mesas.datos?.map((m) => <li key={m.id} className={m.estado}>{m.numero}<small>{m.estado === 'LIBRE' ? 'Libre' : 'Ocupada'}</small></li>)}
        </ul>
      </section>
      {edicion && (
        <Dialogo titulo="Editar producto" alCerrar={() => setEdicion(null)}>
          <form onSubmit={guardar} noValidate>
            <CamposProducto prefijo="edit-" valor={edicion} cambiar={(b) => setEdicion({ ...b, id: edicion.id })} categorias={categorias.datos ?? []} />
            <p className="nota">Los pedidos ya registrados conservan el precio anterior.</p>
            <div className="botones">
              <button type="button" id="btn-cancelar-edicion" className="boton claro" onClick={() => setEdicion(null)}>Cancelar</button>
              <button type="submit" id="btn-guardar-cambios" className="boton" disabled={trabajando}>Guardar cambios</button>
            </div>
          </form>
        </Dialogo>
      )}
    </Pagina>
  );
}

export function Categorias() {
  const { datos, fallo, recargar } = useDatos<Categoria[]>('/api/categorias');
  const [nombre, setNombre] = useState('');
  const [edicion, setEdicion] = useState<{ id: number; nombre: string } | null>(null);
  const { ejecutar, trabajando } = useAccion();

  const crear = (e: FormEvent) => {
    e.preventDefault();
    void ejecutar(async () => {
      await api.post('/api/categorias', { nombre });
      setNombre('');
      await recargar();
      return 'Categoría creada';
    });
  };

  const renombrar = (e: FormEvent) => {
    e.preventDefault();
    void ejecutar(async () => {
      await api.put(`/api/categorias/${edicion!.id}`, { nombre: edicion!.nombre });
      setEdicion(null);
      await recargar();
      return 'Categoría actualizada';
    });
  };

  const alternar = (c: Categoria) => ejecutar(async () => {
    await api.patch(`/api/categorias/${c.id}/activa`, { activo: !c.activa });
    await recargar();
    return 'Categoría actualizada';
  });

  return (
    <Pagina titulo="Categorías" ayuda="Los platos de una categoría inactiva no se ofrecen al tomar pedidos." listo={!!datos} fallo={fallo}>
      <section className="bloque">
        <form id="form-categoria" className="fila" onSubmit={crear} noValidate>
          <Campo etiqueta="Nombre de la categoría">
            <input id="cat-nombre" value={nombre} maxLength={40} onChange={(e) => setNombre(e.target.value)} />
          </Campo>
          <button id="btn-crear-categoria" type="submit" className="boton" disabled={trabajando}>Crear categoría</button>
        </form>
      </section>
      <section className="bloque">
        {datos?.length === 0 ? <Vacio>Cree la primera categoría para organizar la carta.</Vacio> : (
          <div className="desplazable">
            <table id="tabla-categorias">
              <thead><tr><th>Categoría</th><th className="num">Productos</th><th>Estado</th><th><span className="oculto">Acciones</span></th></tr></thead>
              <tbody>
                {datos?.map((c) => (
                  <tr key={c.id} id={`categoria-${c.id}`} className={c.activa ? undefined : 'apagado'}>
                    <td>{c.nombre}</td>
                    <td className="num">{c.productos}</td>
                    <td><span className={`badge ${c.activa ? 'activo' : 'inactivo'}`}>{c.activa ? 'Activa' : 'Inactiva'}</span></td>
                    <td className="acciones">
                      <button type="button" id={`btn-renombrar-${c.id}`} className="boton chico claro"
                        onClick={() => setEdicion({ id: c.id, nombre: c.nombre })}>Cambiar nombre</button>
                      <button type="button" id={`btn-toggle-categoria-${c.id}`} className="boton chico claro" disabled={trabajando}
                        onClick={() => alternar(c)}>{c.activa ? 'Desactivar' : 'Activar'}</button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
      {edicion && (
        <Dialogo titulo="Cambiar nombre de la categoría" alCerrar={() => setEdicion(null)}>
          <form onSubmit={renombrar} noValidate>
            <Campo etiqueta="Nombre">
              <input id="cat-nuevo-nombre" value={edicion.nombre} maxLength={40}
                onChange={(e) => setEdicion({ ...edicion, nombre: e.target.value })} />
            </Campo>
            <div className="botones">
              <button type="button" className="boton claro" onClick={() => setEdicion(null)}>Cancelar</button>
              <button type="submit" id="btn-guardar-categoria" className="boton" disabled={trabajando}>Guardar cambios</button>
            </div>
          </form>
        </Dialogo>
      )}
    </Pagina>
  );
}
