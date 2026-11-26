"""Manual de usuario (con capturas reales de las pantallas) y manual tecnico. Uso: python generar_manuales.py [carpeta_capturas]"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "tools"))
import docgen as g  # noqa: E402

CAP = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "wc" / "producto" / "target" / "capturas-manual"
AQUI = Path(__file__).parent


def cap(d, nombre, pie):
    archivo = next(iter(sorted(CAP.glob(f"*_{nombre}.png"))), None)
    if archivo:
        g.imagen(d, archivo, 15, pie)
    else:
        g.nota(d, f"[Captura '{nombre}' no disponible: ejecutar mvn test -Dtest=CapturasPantallasIT]", "pendiente")


# =================================================================== usuario
d = g.nuevo("Manual breve de usuario", "SaborPedidos - Sistema Web de Gestion de Pedidos para Restaurantes", "v1.0.0", "Manual de usuario")
g.h(d, "1. Ingreso al sistema")
g.p(d, "Abra el navegador en la direccion del servidor (en laboratorio: http://localhost:8080). Escriba su usuario y contrasena y pulse 'Ingresar'. "
       "Segun su rol vera su pantalla inicial. Para salir pulse 'Cerrar sesion' (barra lateral).")
cap(d, "login", "Pantalla de acceso")
g.tabla(d, ["Rol", "Usuario demo", "Que puede hacer"], [
    ["Mesero", "mesero1", "Ver mesas, registrar pedidos, anular pedidos pendientes y confirmar entregas"],
    ["Cocina", "cocina1", "Ver pedidos pendientes, iniciarlos y marcarlos como listos"],
    ["Cajero", "cajero1", "Cobrar pedidos entregados"],
    ["Administrador", "admin", "Menu, mesas, usuarios, reportes de ventas y auditoria"],
], [3, 3, 10])
g.nota(d, "Las contrasenas de demostracion estan en el README. No las use en un sistema real.", "aviso")

g.h(d, "2. Mesero: registrar un pedido (proceso P01)")
g.lista(d, [
    "En 'Mesas y pedidos' ubique una mesa LIBRE (verde) y pulse 'Nuevo pedido'.",
    "Escriba la cantidad de cada producto que pidio el cliente (deje en blanco o 0 los demas). Maximo 50 por producto.",
    "Pulse 'Confirmar pedido'. El sistema muestra 'Pedido #N registrado' con el total calculado.",
    "Si hay un error (mesa ocupada, cantidad invalida, producto inactivo) se muestra un mensaje y NO se guarda nada: corrija y reintente.",
    "Si se equivoco y cocina aun no inicio el pedido, pulse 'Anular pedido' en la lista de pedidos en curso: la mesa queda libre.",
], numerada=True)
cap(d, "mesero_tablero", "Tablero del mesero")
cap(d, "nuevo_pedido", "Nuevo pedido")
cap(d, "pedido_registrado", "Confirmacion del pedido")

g.h(d, "3. Cocina y entrega (proceso P02)")
g.lista(d, [
    "Cocina abre 'Bandeja de cocina' y ve los pedidos en orden cronologico.",
    "Pulse 'Iniciar preparacion' cuando empiece y 'Marcar listo' cuando termine.",
    "El mesero ve el pedido en estado 'Listo' y pulsa 'Confirmar entrega' al llevarlo a la mesa.",
    "El sistema no permite saltar pasos: si lo intenta recibira un mensaje de error.",
], numerada=True)
cap(d, "cocina_pendiente", "Bandeja de cocina")
cap(d, "mesero_listo_para_entregar", "Pedido listo para entregar")

g.h(d, "4. Cobro y cierre (proceso P03)")
g.lista(d, [
    "El cajero abre 'Caja' y ve los pedidos entregados con su total.",
    "Escriba el monto recibido (en soles, igual o mayor al total) y pulse 'Cobrar y cerrar'.",
    "El sistema muestra el cambio, cierra el pedido y libera la mesa. Un pedido ya cobrado no puede cobrarse otra vez.",
], numerada=True)
cap(d, "caja_cobro", "Caja")
cap(d, "caja_cobrado", "Cobro registrado con cambio")

g.h(d, "5. Administrador")
g.lista(d, ["'Menu y mesas': cree productos (nombre, precio, categoria), active o desactive productos y cree mesas.",
            "'Usuarios': cree usuarios con rol y desactivelos (un usuario desactivado no puede ingresar).",
            "'Reportes y auditoria': elija fechas y consulte pedidos cerrados y total de ventas; 'Exportar CSV' descarga el mismo reporte; la tabla inferior muestra los ultimos 50 eventos."])
cap(d, "admin_menu_mesas", "Menu y mesas")
cap(d, "admin_reportes_auditoria", "Reportes y auditoria")
g.h(d, "6. Mensajes frecuentes")
g.tabla(d, ["Mensaje", "Significado y accion"], [
    ["Credenciales invalidas", "Usuario o contrasena incorrectos (o usuario desactivado)."],
    ["La mesa N ya tiene un pedido abierto", "Otra persona la ocupo; elija otra mesa."],
    ["Monto insuficiente", "El monto recibido es menor al total; corrijalo."],
    ["Transicion no permitida", "Intento de saltar un paso del flujo; el pedido no cambio."],
    ["Acceso denegado", "Su rol no tiene permiso para esa pantalla."],
], [6, 10])
cap(d, "acceso_denegado", "Acceso denegado por rol")
g.guardar(d, AQUI / "Manual_de_Usuario.docx")

# =================================================================== tecnico
d = g.nuevo("Manual tecnico", "SaborPedidos - instalacion, configuracion, operacion y mantenimiento", "v1.0.0", "Manual tecnico")
g.h(d, "1. Arquitectura")
g.p(d, "Monolito por capas en Java 17 / Spring Boot 3.3.5: web (controladores y plantillas) -> service (casos de uso transaccionales) -> domain (reglas puras) -> repository (Spring Data JPA) -> base de datos. "
       "Seguridad con Spring Security (formulario y HTTP Basic, roles en el servidor). Ver SDD (G03) para los diagramas.")
g.h(d, "2. Instalacion y ejecucion")
g.lista(d, ["Instalar JDK 17 y Maven 3.9.x (o usar el Maven incluido en tools/).", "En la carpeta del producto: mvn spring-boot:run (abre el puerto 8080).",
            "Empaquetar: mvn package -DskipTests -> target/restaurante-pedidos-1.0.0.jar; ejecutar con java -jar.", "La base H2 se crea en ./data/ y persiste entre reinicios."], numerada=True)
g.h(d, "3. Configuracion")
g.tabla(d, ["Propiedad", "Valor por defecto", "Descripcion"], [
    ["server.port", "8080", "Puerto HTTP"],
    ["spring.datasource.url", "jdbc:h2:file:./data/restaurante", "Base de datos (H2). Para PostgreSQL use el perfil 'postgres'."],
    ["restaurante.mesas-demo", "8", "Cantidad de mesas semilla (400 en el perfil 'carga')"],
    ["restaurante.seguridad.cache-autenticacion", "true", "Cache de verificacion BCrypt (mejora G08); false = comportamiento original"],
    ["spring.profiles.active", "-", "carga (pruebas de rendimiento), postgres (produccion), test (pruebas)"],
], [5.5, 4.5, 6])
g.h(d, "4. Base de datos y datos semilla")
g.p(d, "El esquema lo genera Hibernate (ddl-auto=update). DatosDemo carga 4 usuarios, mesas y 9 productos solo si no hay usuarios. Para PostgreSQL: crear la base 'restaurante' y el usuario indicado en DB_USER/DB_PASSWORD.")
g.h(d, "5. API REST")
g.tabla(d, ["Metodo", "Ruta", "Rol", "Proposito"], [
    ["GET", "/api/productos", "Autenticado", "Menu activo"], ["POST", "/api/productos", "ADMIN", "Crear producto"], ["GET", "/api/mesas", "Autenticado", "Disponibilidad"],
    ["POST", "/api/pedidos", "MESERO", "Registrar pedido (admite claveOperacion)"], ["GET", "/api/pedidos?estado=&mesaId=", "Autenticado", "Consultar pedidos"],
    ["GET", "/api/pedidos/{id}", "Autenticado", "Detalle"], ["PATCH", "/api/pedidos/{id}/estado", "COCINA / MESERO segun transicion", "Cambiar estado (incluye ANULADO)"],
    ["POST", "/api/pedidos/{id}/pagos", "CAJERO", "Cobrar y cerrar"], ["GET", "/api/reportes/ventas?desde=&hasta=", "ADMIN", "Reporte consolidado"],
    ["GET", "/api/pedidos/{id}/historial", "Autenticado", "Historial de estados"],
], [1.8, 5.2, 4, 5], tam=8.5)
g.p(d, "Respuestas de error: JSON {estado, mensaje} sin trazas internas (400 datos invalidos, 401 sin autenticar, 403 sin permiso, 404 inexistente, 409 conflicto de regla).")
g.h(d, "6. Pruebas")
g.tabla(d, ["Comando", "Que ejecuta"], [
    ["mvn test", "Pruebas unitarias JUnit 5 + JaCoCo (target/site/jacoco)"], ["mvn verify", "Ademas exige >= 80 % de cobertura de lineas en domain y service"],
    ['mvn test -Dtest="*IT"', "Pruebas de integracion y aceptacion: Selenium, seguridad API, concurrencia, respaldo/persistencia"],
    ["mvn test -Dtest=CapturasPantallasIT", "Genera capturas de pantallas para el manual"], ['mvn test -Dtest="AceptacionWebIT" -Dnavegador=edge', "Aceptacion en Microsoft Edge"],
], [6.5, 9.5])
g.h(d, "7. Respaldo y restauracion")
g.lista(d, ["Detener la aplicacion (cierra el archivo de la base de datos).", "Copiar data/restaurante.mv.db a un medio seguro (respaldo).",
            "Para restaurar: detener la aplicacion, reemplazar el archivo por el respaldo y arrancar de nuevo.", "Verificado automaticamente por RespaldoPersistenciaIT (RP-02). Con PostgreSQL use pg_dump / pg_restore."], numerada=True)
g.h(d, "8. Rendimiento")
g.p(d, "Planes JMeter y scripts en G08_Rendimiento (generar_jmx.py, ejecutar-escenario.ps1, monitor.ps1, analizar.py). Ejecutar siempre con el puerto 8080 libre y en modo no grafico.")
g.h(d, "9. Control de versiones")
g.p(d, "Repositorio Subversion con trunk, branches y tags. La version entregada es la etiqueta tags/v1.0.0. Ver G05 para la politica de permisos (authz), el respaldo portable y los procedimientos de rama, integracion y recuperacion.")
g.h(d, "10. Solucion de problemas")
g.tabla(d, ["Sintoma", "Causa probable", "Solucion"], [
    ["La aplicacion no arranca: puerto 8080 en uso", "Otra instancia viva", "Detener el proceso que escucha en 8080 (Get-NetTCPConnection -LocalPort 8080)"],
    ["Selenium: SessionNotCreated", "Controlador y Chrome de distinta version", "La suite reintenta; si persiste, borrar ~/.cache/selenium"],
    ["Error al iniciar con PostgreSQL", "Base o credenciales inexistentes", "Crear la base 'restaurante' y definir DB_USER / DB_PASSWORD"],
    ["Mesa 'Ocupada' sin pedido visible", "Pedido abierto de una prueba anterior", "Cobrar o anular el pedido; o reiniciar la base borrando data/"],
], [5, 4.5, 6.5], tam=8.5)
g.guardar(d, AQUI / "Manual_Tecnico.docx")
