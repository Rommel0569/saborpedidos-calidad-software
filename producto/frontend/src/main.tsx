import '@fontsource-variable/bricolage-grotesque';
import '@fontsource-variable/instrument-sans';
import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import { App } from './App';
import { ProveedorAvisos } from './comun';
import './estilos.css';

createRoot(document.getElementById('raiz')!).render(
  <StrictMode>
    <BrowserRouter future={{ v7_startTransition: false, v7_relativeSplatPath: true }}>
      <ProveedorAvisos>
        <App />
      </ProveedorAvisos>
    </BrowserRouter>
  </StrictMode>,
);
