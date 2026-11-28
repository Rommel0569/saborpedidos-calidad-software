import { ReactNode, useCallback, useEffect, useState } from 'react';
import { Link, Navigate, NavLink, Route, Routes, useLocation, useNavigate } from 'react-router-dom';
import { alExpirarSesion, api, olvidarCsrf, Rol, Usuario } from './api';
import { useAccion } from './comun';
import { Caja } from './paginas/Caja';
import { CartaYMesas, Categorias } from './paginas/Carta';
import { Cocina } from './paginas/Cocina';
import { Consulta } from './paginas/Consulta';
import { Ingreso } from './paginas/Ingreso';
import { Mesas, NuevoPedido } from './paginas/Mesero';
import { Reportes } from './paginas/Reportes';
import { Usuarios } from './paginas/Usuarios';
import { ContextoSesion, INICIO, ROLES, useSesion } from './sesion';

const MENU: { ruta: string; id: string; texto: string; roles: Rol[] }[] = [
  { ruta: '/mesero', id: 'nav-mesero', texto: 'Mesas', roles: ['MESERO'] },
  { ruta: '/cocina', id: 'nav-cocina', texto: 'Cocina', roles: ['COCINA'] },
  { ruta: '/caja', id: 'nav-caja', texto: 'Caja', roles: ['CAJERO'] },
  { ruta: '/admin', id: 'nav-admin', texto: 'Carta y mesas', roles: ['ADMIN'] },
  { ruta: '/admin/categorias', id: 'nav-categorias', texto: 'Categorías', roles: ['ADMIN'] },
  { ruta: '/admin/usuarios', id: 'nav-usuarios', texto: 'Usuarios', roles: ['ADMIN'] },
  { ruta: '/pedidos', id: 'nav-consulta', texto: 'Pedidos', roles: ['ADMIN', 'MESERO'] },
  { ruta: '/admin/reportes', id: 'nav-reportes', texto: 'Reportes', roles: ['ADMIN'] },
];

export function App() {
  // undefined = todavía no se sabe si hay sesión
  const [usuario, setUsuario] = useState<Usuario | null | undefined>(undefined);

  const { pathname } = useLocation();
  useEffect(() => { window.scrollTo(0, 0); }, [pathname]);

  useEffect(() => {
    alExpirarSesion(() => { olvidarCsrf(); setUsuario(null); });
    api.get<Usuario>('/api/auth/me').then(setUsuario).catch(() => setUsuario(null));
  }, []);

  const ingresar = useCallback(async (nombre: string, clave: string) => {
    await api.formulario('/api/auth/login', { username: nombre, password: clave });
    olvidarCsrf();                       // el token cambia al iniciar sesión
    const actual = await api.get<Usuario>('/api/auth/me');
    setUsuario(actual);
    return actual;
  }, []);

  const salir = useCallback(async () => {
    await api.post('/api/auth/logout');
    olvidarCsrf();
    setUsuario(null);
  }, []);

  if (usuario === undefined) return <main className="pagina" data-listo="false"><p className="cargando">Cargando…</p></main>;

  const solo = (roles: Rol[], pagina: ReactNode) => {
    if (!usuario) return <Navigate to="/login" replace />;
    return roles.includes(usuario.rol) ? pagina : <Denegado />;
  };

  return (
    <ContextoSesion.Provider value={{ usuario, ingresar, salir }}>
      {usuario && <Barra usuario={usuario} />}
      <Routes>
        <Route path="/login" element={usuario ? <Navigate to={INICIO[usuario.rol]} replace /> : <Ingreso />} />
        <Route path="/mesero" element={solo(['MESERO'], <Mesas />)} />
        <Route path="/mesero/nuevo" element={solo(['MESERO'], <NuevoPedido />)} />
        <Route path="/cocina" element={solo(['COCINA'], <Cocina />)} />
        <Route path="/caja" element={solo(['CAJERO'], <Caja />)} />
        <Route path="/admin" element={solo(['ADMIN'], <CartaYMesas />)} />
        <Route path="/admin/categorias" element={solo(['ADMIN'], <Categorias />)} />
        <Route path="/admin/usuarios" element={solo(['ADMIN'], <Usuarios />)} />
        <Route path="/admin/reportes" element={solo(['ADMIN'], <Reportes />)} />
        <Route path="/pedidos" element={solo(['ADMIN', 'MESERO'], <Consulta />)} />
        <Route path="/acceso-denegado" element={<Denegado />} />
        <Route path="*" element={<Navigate to={usuario ? INICIO[usuario.rol] : '/login'} replace />} />
      </Routes>
    </ContextoSesion.Provider>
  );
}

function Barra({ usuario }: { usuario: Usuario }) {
  const { salir } = useSesion();
  const { ejecutar, trabajando } = useAccion();
  const navegar = useNavigate();
  return (
    <header className="barra">
      <Link to={INICIO[usuario.rol]} className="marca">SaborPedidos</Link>
      <nav id="menu-nav" aria-label="Principal">
        {MENU.filter((m) => m.roles.includes(usuario.rol)).map((m) => (
          <NavLink key={m.ruta} to={m.ruta} id={m.id} end>{m.texto}</NavLink>
        ))}
      </nav>
      <div className="quien">
        <span>
          <b id="usuario-actual">{usuario.username}</b>
          <small id="rol-actual">{ROLES[usuario.rol]}</small>
        </span>
        <button type="button" id="btn-logout" className="boton claro" disabled={trabajando}
          onClick={() => ejecutar(async () => { await salir(); navegar('/login'); return 'Sesión cerrada correctamente'; })}>
          Cerrar sesión
        </button>
      </div>
    </header>
  );
}

function Denegado() {
  return (
    <main className="pagina centrada" data-listo="true">
      <h1 id="titulo-denegado">Acceso denegado</h1>
      <p>Su rol no tiene permiso para abrir esta pantalla.</p>
      <Link className="boton" id="btn-inicio" to="/">Volver al inicio</Link>
    </main>
  );
}
