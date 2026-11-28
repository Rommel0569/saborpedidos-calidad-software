import { FormEvent, useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Campo, useAccion } from '../comun';
import { INICIO, useSesion } from '../sesion';

export function Ingreso() {
  const { ingresar } = useSesion();
  const { ejecutar, trabajando } = useAccion();
  const navegar = useNavigate();
  const [usuario, setUsuario] = useState('');
  const [clave, setClave] = useState('');
  useEffect(() => { document.title = 'Ingresar | SaborPedidos'; }, []);

  const enviar = (e: FormEvent) => {
    e.preventDefault();
    void ejecutar(async () => {
      const actual = await ingresar(usuario, clave);
      navegar(INICIO[actual.rol], { replace: true });
    });
  };

  return (
    <main className="ingreso" data-listo="true">
      <section className="portada" aria-hidden="true">
        <p className="lema">De la mesa a la cocina y a la caja, sin perder una comanda.</p>
        <ol className="muestra">
          <li className="PENDIENTE"><b>Mesa 4</b><span>2 lomo saltado</span><span>1 chicha morada</span></li>
          <li className="EN_PREPARACION"><b>Mesa 7</b><span>1 rocoto relleno</span><span>1 ceviche clásico</span></li>
          <li className="LISTO"><b>Mesa 2</b><span>3 ají de gallina</span></li>
        </ol>
      </section>
      <form id="form-login" className="acceso" onSubmit={enviar} noValidate>
        <h1>SaborPedidos</h1>
        <p>Ingrese con su cuenta del restaurante.</p>
        <Campo etiqueta="Usuario">
          <input id="username" name="username" autoComplete="username" autoCapitalize="none" autoFocus
            value={usuario} onChange={(e) => setUsuario(e.target.value)} />
        </Campo>
        <Campo etiqueta="Contraseña">
          <input id="password" name="password" type="password" autoComplete="current-password"
            value={clave} onChange={(e) => setClave(e.target.value)} />
        </Campo>
        <button id="btn-login" type="submit" className="boton grande" disabled={trabajando}>Ingresar</button>
      </form>
    </main>
  );
}
