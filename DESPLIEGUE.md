# Publicar SaborPedidos en internet (Supabase + Render)

Supabase guarda los datos (PostgreSQL). Render ejecuta la aplicación (Java). Se necesitan unos 20 minutos.

> Las contraseñas se escriben **solo en los paneles** de Supabase y Render. No las pongan en el código, en el repositorio ni en un chat.

## 1. Base de datos en Supabase

1. Crear una cuenta en <https://supabase.com> y un proyecto nuevo. Elegir la región más cercana y guardar la contraseña de la base.
2. En el proyecto, pulsar **Connect** y copiar los datos de **Session pooler** (servidor, puerto, usuario).
   La conexión directa usa IPv6 y no funciona desde muchos servicios gratuitos.
3. Con esos datos se arman tres valores:

| Variable | Forma |
|---|---|
| `DB_URL` | `jdbc:postgresql://SERVIDOR:5432/postgres?sslmode=require` |
| `DB_USER` | `postgres.IDENTIFICADOR_DEL_PROYECTO` |
| `DB_PASSWORD` | la contraseña del paso 1 |

No hay que crear tablas: la aplicación las crea al arrancar, en un esquema propio llamado `saborpedidos`.

## 2. Aplicación en Render

1. Subir esta versión a GitHub.
2. En <https://render.com>: **New > Blueprint** y elegir el repositorio. Render lee `render.yaml`.
3. Escribir las tres variables de la base y las claves iniciales de las cuatro cuentas
   (`ADMIN_PASSWORD`, `MESERO_PASSWORD`, `COCINA_PASSWORD`, `CAJERO_PASSWORD`). Cada una de **10 caracteres o más** y distinta.
4. Esperar la construcción. La dirección tendrá la forma `https://saborpedidos.onrender.com`.

Las claves iniciales se usan solo la primera vez, cuando la base está vacía.

## 3. Comprobar

- `https://SU-DIRECCION/actuator/health` responde `{"status":"UP"}`.
- Ingresar como `admin` y recorrer: pedido, cocina, entrega, caja y reporte.

## A tener en cuenta

- En los planes gratuitos el servicio puede dormirse tras un rato sin uso y tardar en responder la primera vez.
  Abran la dirección unos minutos antes de exponer. Las condiciones de cada plan cambian: revísenlas al registrarse.
- Para la exposición, tengan también la versión local lista (`mvn spring-boot:run`) por si falla la red.

## Probar el contenedor en su PC (opcional)

```bash
docker compose up --build        # http://localhost:8080  (claves de ejemplo en docker-compose.yml)
```
