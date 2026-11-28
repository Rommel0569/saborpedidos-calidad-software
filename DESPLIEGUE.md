# Publicar SaborPedidos en internet, sin Docker

| Pieza | Qué hace |
|---|---|
| **Supabase** | Guarda los datos (PostgreSQL) |
| **Railway** | Ejecuta la aplicación Java y sirve la interfaz React. Se arma desde el `pom.xml`, sin Dockerfile |

Supabase no ejecuta aplicaciones Java, por eso hacen falta las dos.

> Las contraseñas se escriben **solo** en los paneles de Supabase y Railway o en el archivo local `.env`.
> No las pongan en el código, en el repositorio ni en un chat.

## Paso 1. Base de datos en Supabase

1. Crear una cuenta en <https://supabase.com> y un proyecto nuevo (`saborpedidos`). Elegir la región de Sudamérica o la más cercana y guardar la contraseña de la base.
2. En el proyecto, pulsar **Connect** y buscar **Session pooler** (puerto 5432). Se puede elegir la pestaña **JDBC**.
   No usar la conexión directa (suele ser solo IPv6) ni el puerto 6543.

No hay que crear tablas: la aplicación las crea al arrancar, en un esquema propio llamado `saborpedidos`.

## Paso 2. Probar desde su PC

```powershell
cd producto
powershell -ExecutionPolicy Bypass -File conectar-supabase.ps1
```

La primera vez crea el archivo `.env`. Complétenlo con:

| Variable | Valor |
|---|---|
| `DB_URL` | `jdbc:postgresql://SERVIDOR:5432/postgres?sslmode=require` |
| `DB_USER` | `postgres.IDENTIFICADOR_DEL_PROYECTO` |
| `DB_PASSWORD` | la contraseña de la base |
| `ADMIN_PASSWORD`, `MESERO_PASSWORD`, `COCINA_PASSWORD`, `CAJERO_PASSWORD` | claves de entrada: 10 caracteres o más, distintas |

Ejecuten el script otra vez, abran <http://localhost:8080> y entren como `admin` con la clave que eligieron.
En Supabase, **Table Editor** (esquema `saborpedidos`) se ven los datos.

Las claves iniciales se usan solo la primera vez, cuando la base está vacía.

## Paso 3. Publicar en Railway

1. El código está en la rama `main` de GitHub.
2. En <https://railway.com>: **New Project > Deploy from GitHub repo**, elegir el repositorio.
3. En el servicio, **Settings**: *Root Directory* `producto`, rama `main`, *Healthcheck Path* `/actuator/health`.
4. En **Variables**, copiar las siete de su `.env` y agregar:

| Variable | Valor |
|---|---|
| `SPRING_PROFILES_ACTIVE` | `nube` |
| `RAILPACK_JDK_VERSION` | `17` |

5. En **Settings > Networking**, pulsar **Generate Domain**. Esa es la dirección pública.

## Comprobar

- `https://SU-DIRECCION/actuator/health` responde `{"status":"UP"}`.
- Recorrer: pedido, cocina, entrega, caja y reporte, entrando desde un celular.

## A tener en cuenta

- Railway ofrece un crédito de prueba limitado y los planes cambian: revisen las condiciones al registrarse.
- Tengan lista la versión local (`mvn spring-boot:run`) por si falla la red en la exposición.
