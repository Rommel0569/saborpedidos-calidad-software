import { FormEvent, useState } from 'react';
import { api, Cuenta, Rol } from '../api';
import { Campo, Dialogo, Pagina, useAccion, useDatos } from '../comun';
import { ROLES, useSesion } from '../sesion';

const VACIO = { username: '', nombre: '', password: '', rol: 'MESERO' as Rol };
const OPCIONES = Object.entries(ROLES).map(([valor, texto]) => <option key={valor} value={valor}>{texto}</option>);

export function Usuarios() {
  const { usuario } = useSesion();
  const { datos, fallo, recargar } = useDatos<Cuenta[]>('/api/usuarios');
  const [nuevo, setNuevo] = useState(VACIO);
  const [edicion, setEdicion] = useState<Cuenta | null>(null);
  const { ejecutar, trabajando } = useAccion();

  const crear = (e: FormEvent) => {
    e.preventDefault();
    void ejecutar(async () => {
      await api.post('/api/usuarios', nuevo);
      setNuevo(VACIO);
      await recargar();
      return 'Usuario creado';
    });
  };

  const guardarRol = (e: FormEvent) => {
    e.preventDefault();
    void ejecutar(async () => {
      await api.patch(`/api/usuarios/${edicion!.id}/rol`, { rol: edicion!.rol });
      setEdicion(null);
      await recargar();
      return 'Usuario actualizado';
    });
  };

  const alternar = (u: Cuenta) => ejecutar(async () => {
    await api.patch(`/api/usuarios/${u.id}/activo`, { activo: !u.activo });
    await recargar();
    return 'Usuario actualizado';
  });

  return (
    <Pagina titulo="Usuarios" ayuda="Cuentas del personal y lo que cada una puede hacer." listo={!!datos} fallo={fallo}>
      <section className="bloque">
        <h2>Nuevo usuario</h2>
        <form id="form-usuario" className="fila" onSubmit={crear} noValidate>
          <Campo etiqueta="Usuario">
            <input id="u-username" autoComplete="off" autoCapitalize="none" value={nuevo.username}
              onChange={(e) => setNuevo({ ...nuevo, username: e.target.value })} />
          </Campo>
          <Campo etiqueta="Nombre">
            <input id="u-nombre" autoComplete="off" value={nuevo.nombre} onChange={(e) => setNuevo({ ...nuevo, nombre: e.target.value })} />
          </Campo>
          <Campo etiqueta="Contraseña (mínimo 6)">
            <input id="u-password" type="password" autoComplete="new-password" value={nuevo.password}
              onChange={(e) => setNuevo({ ...nuevo, password: e.target.value })} />
          </Campo>
          <Campo etiqueta="Rol">
            <select id="u-rol" value={nuevo.rol} onChange={(e) => setNuevo({ ...nuevo, rol: e.target.value as Rol })}>{OPCIONES}</select>
          </Campo>
          <button id="btn-crear-usuario" type="submit" className="boton" disabled={trabajando}>Crear usuario</button>
        </form>
      </section>
      <section className="bloque">
        <div className="desplazable">
          <table id="tabla-usuarios">
            <thead><tr><th>Usuario</th><th>Nombre</th><th>Rol</th><th>Estado</th><th><span className="oculto">Acciones</span></th></tr></thead>
            <tbody>
              {datos?.map((u) => (
                <tr key={u.id} id={`usuario-${u.username}`} className={u.activo ? undefined : 'apagado'}>
                  <td>{u.username}</td>
                  <td>{u.nombre}</td>
                  <td>{ROLES[u.rol]}</td>
                  <td><span className={`badge ${u.activo ? 'activo' : 'inactivo'}`}>{u.activo ? 'Activo' : 'Inactivo'}</span></td>
                  <td className="acciones">
                    {u.username === usuario?.username ? <small>Su cuenta</small> : (
                      <>
                        <button type="button" id={`btn-rol-${u.username}`} className="boton chico claro" onClick={() => setEdicion(u)}>Cambiar rol</button>
                        <button type="button" id={`btn-activo-${u.username}`} className="boton chico claro" disabled={trabajando}
                          onClick={() => alternar(u)}>{u.activo ? 'Desactivar' : 'Activar'}</button>
                      </>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
      {edicion && (
        <Dialogo titulo={`Cambiar rol de ${edicion.username}`} alCerrar={() => setEdicion(null)}>
          <form onSubmit={guardarRol} noValidate>
            <Campo etiqueta="Nuevo rol">
              <select id="rol-nuevo" value={edicion.rol} onChange={(e) => setEdicion({ ...edicion, rol: e.target.value as Rol })}>{OPCIONES}</select>
            </Campo>
            <p className="nota">Si tiene una sesión abierta, se cerrará.</p>
            <div className="botones">
              <button type="button" className="boton claro" onClick={() => setEdicion(null)}>Cancelar</button>
              <button type="submit" id="btn-guardar-rol" className="boton" disabled={trabajando}>Guardar cambios</button>
            </div>
          </form>
        </Dialogo>
      )}
    </Pagina>
  );
}
