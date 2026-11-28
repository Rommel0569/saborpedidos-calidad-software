# SaborPedidos 2.0

Sistema web de gestión de pedidos para restaurantes. Interfaz en **React + TypeScript**, API en **Java 17 + Spring Boot**, base de datos **H2** (local) o **PostgreSQL / Supabase**.

## Requisitos

| Herramienta | Versión probada |
|---|---|
| JDK | 17 |
| Apache Maven | 3.9.9 |
| Google Chrome (solo pruebas de navegador) | 158 |

No hace falta instalar Node: Maven lo descarga la primera vez para compilar la interfaz.

## Ejecutar

```bash
mvn spring-boot:run        # http://localhost:8080
```

Los datos se guardan en `./data/restaurante-v2.mv.db`. Para empezar de cero, detener la aplicación y borrar `data/`.

| Usuario | Clave | Rol |
|---|---|---|
| admin | admin123 | Administrador |
| mesero1 | mesero123 | Mesero |
| cocina1 | cocina123 | Cocina |
| cajero1 | cajero123 | Cajero |

Son claves de demostración para uso local. El perfil `nube` exige claves propias de 10 caracteres o más.

### Desarrollo de la interfaz

```bash
mvn spring-boot:run                      # API en el puerto 8080
cd frontend && npm install && npm run dev   # interfaz con recarga en http://localhost:5173
```

### Con PostgreSQL

Variables `DB_URL`, `DB_USER` y `DB_PASSWORD`, y `SPRING_PROFILES_ACTIVE=postgres`.
Para publicar en internet, ver [DESPLIEGUE.md](../DESPLIEGUE.md).

## Probar

```bash
mvn verify                # 95 pruebas unitarias; exige 80 % de líneas en domain y service
mvn test -Dtest="*IT"     # 53 pruebas de integración, seguridad y navegador (ejecutar antes mvn verify)
mvn test -Dtest=AceptacionWebIT -Dnavegador.visible=true          # viendo el navegador
mvn test -Dtest=CapturasPantallasIT -Dnavegador.ventana=390,844   # capturas en tamaño teléfono
```

## Funciones

- **Mesero:** estado y cuenta de cada mesa, toma de pedidos con indicaciones por plato, pedidos adicionales en una mesa ocupada, entrega y anulación.
- **Cocina:** comandas por preparar y en preparación, con actualización automática; marca los platos agotados.
- **Caja:** una cuenta por mesa; cobro en efectivo (calcula el cambio) o con Yape (anota el número de operación).
- **Administrador:** productos, categorías, mesas, usuarios y roles, consulta de pedidos con historial, ventas por forma de pago, platos más vendidos, CSV y auditoría.

## Reglas del salón

- Una mesa libre se abre con un pedido; mientras esté ocupada admite pedidos adicionales, cada uno como una comanda aparte.
- La cuenta se cobra completa cuando todos los pedidos de la mesa están entregados; recién entonces queda libre.
- Anular un pedido libera la mesa solo si no le queda otro abierto.

## Seguridad

- Sesión con cookie `HttpOnly` y token CSRF; HTTP Basic para la API.
- Autorización por rol en el servidor.
- Contraseñas con BCrypt.
- Bloqueo de cinco minutos tras cinco intentos fallidos.
- Cambiar el rol o desactivar una cuenta cierra su sesión.
- Política de contenido (CSP) restrictiva.

## API

| Método y ruta | Quién |
|---|---|
| `POST /api/auth/login`, `POST /api/auth/logout`, `GET /api/auth/me`, `GET /api/auth/csrf` | todos |
| `GET /api/productos`, `GET /api/categorias`, `GET /api/mesas` | con sesión |
| `GET /api/productos/todos`, `POST/PUT/PATCH` de productos, categorías y mesas | administrador |
| `POST /api/pedidos` | mesero |
| `GET /api/pedidos`, `GET /api/pedidos/{id}`, `GET /api/pedidos/{id}/historial` | con sesión |
| `PATCH /api/pedidos/{id}/estado` | según el estado |
| `POST /api/mesas/{id}/cobro`, `POST /api/pedidos/{id}/pagos` | cajero |
| `PATCH /api/productos/{id}/agotado` | cocina y administrador |
| `/api/usuarios/**`, `/api/reportes/**`, `/api/auditoria` | administrador |

## Estructura

```
frontend/src                  interfaz React
src/main/java/.../domain      reglas de negocio puras
src/main/java/.../service     casos de uso transaccionales
src/main/java/.../web         API REST
src/main/java/.../config      seguridad, rutas y datos iniciales
src/main/resources/db         migraciones (Flyway)
```

## Limitaciones

- Para clientes en el local: sin delivery, para llevar ni reservas.
- Sin pasarela de pagos: Yape solo se anota y el cajero verifica el abono en su teléfono.
- Sin tarjeta, propinas, descuentos ni división de la cuenta entre varias personas.
- El bloqueo por intentos y la caché de autenticación viven en memoria: valen para una sola instancia.
- Las pruebas de rendimiento con JMeter se hicieron sobre la versión 1.0.0 y no se han repetido.

## Asistencia de IA

El código y las pruebas se elaboraron con asistencia de IA (Claude, Anthropic) bajo la dirección del equipo.
