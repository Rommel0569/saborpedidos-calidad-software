// Sesión y roles. Vive aparte para que las páginas no tengan que importar la aplicación completa.
import { createContext, useContext } from 'react';
import type { Rol, Usuario } from './api';

export const ROLES: Record<Rol, string> = { ADMIN: 'Administrador', MESERO: 'Mesero', COCINA: 'Cocina', CAJERO: 'Cajero' };
export const INICIO: Record<Rol, string> = { ADMIN: '/admin', MESERO: '/mesero', COCINA: '/cocina', CAJERO: '/caja' };

export interface Sesion {
  usuario: Usuario | null;
  ingresar: (usuario: string, clave: string) => Promise<Usuario>;
  salir: () => Promise<void>;
}

export const ContextoSesion = createContext<Sesion>(null!);
export const useSesion = () => useContext(ContextoSesion);
