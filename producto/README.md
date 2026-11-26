# SaborPedidos - Sistema Web de Gestion de Pedidos para Restaurantes

Producto integrador del Trabajo Final de Calidad de Software (UNSA, Grupo E). Version **1.0.0**.

## Requisitos
| Herramienta | Version probada |
|---|---|
| JDK | 17 (Oracle 17.0.12) |
| Apache Maven | 3.9.9 |
| Navegador (solo Selenium) | Google Chrome 158 (el controlador lo descarga Selenium Manager) |
| Apache JMeter (solo rendimiento) | 5.6.3 |
| PostgreSQL (solo perfil `postgres`) | 14 o superior |

## Ejecucion (base H2 en archivo, sin instalar nada mas)
```bash
mvn spring-boot:run
# abrir http://localhost:8080  -> los datos persisten en ./data/restaurante.mv.db
```
Con PostgreSQL: crear la base `restaurante` y ejecutar
`mvn spring-boot:run -Dspring-boot.run.profiles=postgres` (variables `DB_USER`, `DB_PASSWORD`).

## Credenciales de demostracion (NO usar en sistemas reales)
| Usuario | Clave | Rol | Pantalla inicial |
|---|---|---|---|
| admin | admin123 | ADMIN | Menu y mesas, usuarios, reportes y auditoria |
| mesero1 | mesero123 | MESERO | Mesas y pedidos (P01), confirmar entrega (P02) |
| cocina1 | cocina123 | COCINA | Bandeja de cocina (P02) |
| cajero1 | cajero123 | CAJERO | Caja (P03) |

Los datos semilla (4 usuarios, 8 mesas, 9 productos de los cuales 1 inactivo) se crean solo si la base esta vacia (`config/DatosDemo.java`).
Para reiniciar la base: detener la aplicacion y borrar la carpeta `data/`.

## Los tres procesos
1. **P01 Registro de pedido** (mesero): elegir mesa libre, indicar cantidades, confirmar.
2. **P02 Preparacion y entrega** (cocina y mesero): iniciar preparacion -> listo -> entregado.
3. **P03 Cobro y cierre** (cajero): registrar monto recibido; se cierra el pedido y se libera la mesa.

## Comandos de prueba
```bash
mvn test                       # pruebas unitarias (JUnit 5 + Mockito) y reporte JaCoCo
mvn verify                     # ademas exige >= 80 % de lineas en los paquetes domain y service
mvn test -Dtest="*IT"          # integracion y aceptacion: Selenium (Chrome sin cabeza), seguridad API, concurrencia, respaldo/persistencia
mvn test -Dtest="*IT" -Dnavegador.visible=true   # idem, mostrando el navegador
mvn test -Dtest=AceptacionWebIT -Dnavegador=edge "-Dwebdriver.edge.driver=<ruta>\msedgedriver.exe"   # segundo navegador (RNF-08)
mvn test -Dtest=CapturasPantallasIT   # capturas de las pantallas para el manual (target/capturas-manual)
```
Nota sobre Edge: Selenium Manager 0.4.25 consulta un dominio de Microsoft ya retirado; descargue msedgedriver de la misma
version que su Edge desde https://msedgedriver.microsoft.com/<version>/edgedriver_win64.zip e indiquelo con -Dwebdriver.edge.driver.
Los resultados esperados con la version 1.0.0: 73 pruebas unitarias y 38 de integracion/aceptacion aprobadas.
Reportes: `target/surefire-reports/` (resultados), `target/site/jacoco/index.html` (cobertura),
`target/capturas-selenium/` (capturas y HTML si una prueba Selenium falla).

## API HTTP (para JMeter)
Autenticacion HTTP Basic (o sesion). Rutas: `GET /api/productos`, `GET /api/mesas`, `POST /api/pedidos`,
`GET /api/pedidos?estado=&mesaId=`, `GET /api/pedidos/{id}`, `PATCH /api/pedidos/{id}/estado`,
`POST /api/pedidos/{id}/pagos`, `GET /api/reportes/ventas?desde=&hasta=`, `GET /api/pedidos/{id}/historial`.
`POST /api/auth/login` del diseno preliminar se sustituyo por sesion/HTTP Basic (decision de diseno registrada en el SDD).

## Estructura
```
src/main/java/.../model       entidades JPA
src/main/java/.../domain      reglas de negocio puras (probadas con JUnit)
src/main/java/.../service     casos de uso transaccionales
src/main/java/.../repository  Spring Data JPA
src/main/java/.../web         controlador de pantallas y API REST
src/main/java/.../config      seguridad y datos semilla
src/main/resources/templates  pantallas Thymeleaf (identificadores estables para Selenium)
```

## Limitaciones
- Sin pagos con tarjeta, propinas, descuentos, pagos parciales ni division de cuentas (alcance del Entregable 1).
- El servicio externo de pagos esta **simulado**: el cobro es un registro interno en efectivo.
- Las credenciales de demostracion son publicas y debiles a proposito.
- HTTP sin cifrado: valido solo para laboratorio local.

## Componentes de terceros
Spring Boot 3.3.5, Spring Security, Spring Data JPA, Thymeleaf, H2, PostgreSQL JDBC, JUnit 5, Mockito, JaCoCo 0.8.12,
Selenium 4.25.0, Apache JMeter 5.6.3 (ver licencias en `G00_Herramientas`).

## Asistencia de IA
El codigo, las pruebas y la documentacion se elaboraron con asistencia de un asistente de IA (Claude, Anthropic)
bajo la direccion del equipo. El equipo debe revisar, comprender y poder explicar cada parte en la sustentacion.
