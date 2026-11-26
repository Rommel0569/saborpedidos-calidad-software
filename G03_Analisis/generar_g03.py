"""Genera el SDD de G03 (referencia academica IEEE 1016)."""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "tools"))
import docgen as g  # noqa: E402

PNG = Path(__file__).parent / "png"
MOCK = Path(__file__).parent / "png_mockups"

d = g.nuevo("Descripcion del Diseno del Software (SDD)", "Guia 3 - Analisis de sistemas | Referencia academica: IEEE 1016", "v1.0.0", "G03")
g.tabla(d, ["Control de version", ""], [
    ["Version del documento", "1.1 (incorpora el diseno del cambio CC-01: anulacion de pedidos PENDIENTES)"],
    ["Historial", "1.0 diseno de la linea base BL-1.0.0 | 1.1 cambio CC-01 (estado ANULADO, transicion PENDIENTE->ANULADO, boton 'Anular')"],
    ["Fuentes editables", "G03_Analisis/uml/*.puml (PlantUML) y G03_Analisis/mockups/*.puml (PlantUML Salt)"],
    ["Declaracion", "IEEE 1016 se usa como referencia de estructura; no se declara conformidad normativa completa."],
], [4.5, 11.5])

g.h(d, "1. Introduccion")
g.p(d, "Este documento describe como se disena SaborPedidos para cumplir la ERS: estructura, comportamiento, informacion e interfaz, con trazabilidad hacia requisitos y codigo. "
       "Explica los tres procesos del producto: P01 registro de pedidos, P02 preparacion y entrega, P03 cobro y cierre.")

g.h(d, "2. Interesados y preocupaciones de diseno")
g.tabla(d, ["Interesado", "Preocupacion", "Como la atiende el diseno", "Vista"], [
    ["Mesero", "Registrar rapido y sin duplicados", "Clave de operacion (RF-21), validacion en servidor, formulario simple", "Comportamiento, Interfaz"],
    ["Cocina", "Ver solo lo pendiente y estabilidad del detalle", "Bandeja por estados; el detalle no se edita tras crear el pedido (C-01)", "Comportamiento"],
    ["Cajero", "Importes exactos y un solo pago", "BigDecimal, ValidadorPago, restriccion unica pago-pedido, transaccion unica", "Informacion, Comportamiento"],
    ["Administrador / propietario", "Control de acceso y reportes confiables", "Roles en servidor; auditoria; reporte consolidado", "Estructura, Informacion"],
    ["Equipo de desarrollo", "Cambiar reglas sin romper nada", "Reglas puras en el paquete domain, probadas con JUnit (99.5 % de lineas)", "Estructura"],
    ["Evaluador de calidad", "Probar por HTTP y por interfaz", "API REST estable + identificadores estables en las pantallas", "Interfaz, Despliegue"],
    ["Docente", "Trazabilidad requisito-diseno-codigo-prueba", "Seccion 8 y matriz de trazabilidad", "Todas"],
], [3, 4, 6, 3], tam=8.5)

g.h(d, "3. Vistas de diseno")
g.h(d, "3.1 Vista de contexto y arquitectura (despliegue)", 2)
g.p(d, "Monolito por capas: navegador -> seguridad -> controladores -> servicios -> dominio y repositorios -> base de datos. Se elige monolito por tamano y calendario (decision D-01).")
g.imagen(d, PNG / "08_arquitectura.png", 15, "Figura 1. Arquitectura por capas y herramientas de calidad.")
g.h(d, "3.2 Vista de casos de uso (funcional)", 2)
g.imagen(d, PNG / "01_casos_de_uso.png", 15, "Figura 2. Diagrama de casos de uso por rol.")
g.h(d, "3.3 Vista de estructura (clases)", 2)
g.imagen(d, PNG / "02_clases.png", 16, "Figura 3. Diagrama de clases: entidades, reglas de dominio y servicios.")
g.h(d, "3.4 Vista de comportamiento: flujo completo del pedido (proceso critico)", 2)
g.p(d, "El diagrama de actividad con carriles muestra los tres procesos de extremo a extremo y las decisiones de validacion; el diagrama de estados fija el ciclo de vida permitido.")
g.imagen(d, PNG / "05_actividad_flujo_completo.png", 16, "Figura 4. Actividad con carriles: P01 -> P02 -> P03.")
g.imagen(d, PNG / "03_estados_pedido.png", 14, "Figura 5. Estados del pedido y transiciones validas (incluye ANULADO por CC-01).")
g.imagen(d, PNG / "04_secuencia_registrar_pedido.png", 16, "Figura 6. Secuencia de CU-01 Registrar pedido.")
g.imagen(d, PNG / "06_secuencia_preparacion_entrega.png", 16, "Figura 7. Secuencia de CU-02 Preparar y entregar.")
g.imagen(d, PNG / "07_secuencia_cobro.png", 16, "Figura 8. Secuencia de CU-03 Cobrar y cerrar.")
g.h(d, "3.5 Vista de informacion (modelo de datos)", 2)
g.imagen(d, PNG / "09_modelo_datos.png", 16, "Figura 9. Modelo de datos: tablas, claves y restricciones.")
g.p(d, "Restricciones relevantes: mesas.numero unico; pagos.pedido_id unico (un pago por pedido); pedidos.clave_operacion unica (idempotencia); precios historicos en detalles_pedido.precio_unitario; "
       "montos DECIMAL(12,2); contrasenas con hash BCrypt.")

g.h(d, "4. Especificacion de casos de uso")
cu = [
    ("CU-01 Registrar pedido (P01)", "Mesero", "RF-06, RF-07, RF-08, RF-09, RF-10, RF-21",
     "Sesion activa con rol MESERO; mesa LIBRE; menu con al menos un producto activo.",
     ["El mesero abre 'Mesas y pedidos' y ve la disponibilidad (RF-06).", "Selecciona una mesa libre y pulsa 'Nuevo pedido'.", "El sistema muestra los productos activos con precio (RF-07).",
      "El mesero indica cantidades y pulsa 'Confirmar pedido'.", "El servidor valida permisos, productos, cantidades y mesa (RF-09), bloquea la mesa y calcula el total con BigDecimal (RF-10).",
      "El servidor guarda cabecera, detalles, historial y auditoria en una transaccion y marca la mesa OCUPADA (RF-08).", "El sistema muestra 'Pedido #N registrado. Total S/ x'."],
     ["A1: el mesero cancela el formulario: no se guarda nada.", "A2: el mesero reenvia la misma confirmacion (misma clave): se devuelve el pedido existente, sin duplicar (RF-21)."],
     ["E1: cantidad no numerica, <= 0 o > maximo: mensaje de error, nada se guarda.", "E2: producto inactivo o inexistente: se rechaza el pedido completo.",
      "E3: mesa ocupada por otro pedido (incluso concurrente): HTTP 409.", "E4: sesion expirada o rol sin permiso: 401/403.", "E5: pedido sin productos: se rechaza."],
     "Pedido PENDIENTE registrado con total exacto, mesa OCUPADA, historial y evento de auditoria."),
    ("CU-02 Preparar y entregar pedido (P02)", "Cocina y mesero", "RF-12, RF-13, RF-14, RF-15, RF-19",
     "Existe un pedido PENDIENTE; usuarios con rol COCINA / MESERO autenticados.",
     ["Cocina consulta la bandeja (pendientes y en preparacion, en orden cronologico).", "Cocina pulsa 'Iniciar preparacion': PENDIENTE -> EN_PREPARACION (RF-12).",
      "Al terminar, pulsa 'Marcar listo': EN_PREPARACION -> LISTO (RF-13).", "El mesero ve el pedido LISTO y pulsa 'Confirmar entrega': LISTO -> ENTREGADO (RF-14).",
      "En cada paso el servidor valida la transicion y el rol (RF-15) y registra usuario, fecha y transicion (RF-19)."],
     ["A1: cocina consulta el detalle antes de iniciar.", "A2 (CC-01): el mesero anula un pedido que sigue PENDIENTE: PENDIENTE -> ANULADO y la mesa queda LIBRE."],
     ["E1: salto de estado (PENDIENTE->ENTREGADO), retroceso o repeticion: HTTP 409, estado intacto.", "E2: rol incorrecto (mesero marca listo): HTTP 403.", "E3: conflicto de concurrencia: gana el primero; el otro recibe 409."],
     "Pedido ENTREGADO con historial completo y habilitado para cobro."),
    ("CU-03 Cobrar y cerrar pedido (P03)", "Cajero", "RF-16, RF-17, RF-18",
     "Pedido ENTREGADO sin pago registrado; cajero autenticado.",
     ["El cajero abre 'Caja' y ve los pedidos ENTREGADOS con su total.", "Ingresa el monto recibido y pulsa 'Cobrar y cerrar'.", "El servidor valida estado y monto (RF-16).",
      "En UNA transaccion registra el pago, cierra el pedido y libera la mesa (RF-17).", "El sistema muestra el cambio a entregar; la venta entra en los reportes (RF-18)."],
     ["A1: el cajero abandona la operacion antes de confirmar."],
     ["E1: monto insuficiente o no numerico: se rechaza y no cambia nada.", "E2: pedido no entregado o ya cerrado (cobro duplicado): HTTP 409.", "E3: falla de base de datos: rollback total (ni pago ni mesa liberada)."],
     "Pago persistido (unico), pedido CERRADO, mesa LIBRE, venta incluida en el reporte."),
]
for nombre, actor, reqs, pre, flujo, alt, exc, post in cu:
    g.h(d, nombre, 2)
    g.tabla(d, ["Campo", "Contenido"], [["Actor(es)", actor], ["Requisitos", reqs], ["Precondiciones", pre], ["Poscondiciones", post]], [3.2, 12.8])
    g.p(d, "Flujo principal", negrita=True)
    g.lista(d, flujo, numerada=True)
    g.p(d, "Flujos alternativos", negrita=True)
    g.lista(d, alt)
    g.p(d, "Excepciones", negrita=True)
    g.lista(d, exc)

g.h(d, "5. Interfaz: mockups y pantallas")
g.p(d, "Los mockups son fuentes editables PlantUML Salt (G03_Analisis/mockups). Las pantallas implementadas conservan los mismos nombres y flujos; los controles tienen identificadores estables (btn-confirmar, btn-iniciar-N, btn-cobrar-N, etc.).")
for f, cap in [("M01_login", "M01 Acceso"), ("M02_mesero_tablero", "M02 Tablero del mesero"), ("M03_nuevo_pedido", "M03 Nuevo pedido"),
               ("M04_cocina", "M04 Bandeja de cocina"), ("M05_caja", "M05 Caja"), ("M06_reportes", "M06 Reportes y auditoria")]:
    g.imagen(d, MOCK / f"{f}.png", 14, cap)

g.h(d, "6. Decisiones de diseno")
g.tabla(d, ["ID", "Decision", "Alternativas", "Justificacion"], [
    ["D-01", "Monolito por capas (Spring Boot)", "Microservicios", "Tamano y calendario; pruebas transaccionales y depuracion mas simples."],
    ["D-02", "Reglas de negocio en el paquete domain, puras y sin dependencias de framework", "Reglas en controladores o en JavaScript", "Se prueban con JUnit sin base de datos; una sola fuente de verdad."],
    ["D-03", "Bloqueo pesimista de la mesa al crear pedidos", "Bloqueo optimista; restriccion en BD", "Garantiza un solo pedido abierto por mesa bajo concurrencia (RNF-10)."],
    ["D-04", "BigDecimal y DECIMAL(12,2) para dinero", "double", "Evita errores de punto flotante (RNF-09)."],
    ["D-05", "Autenticacion por sesion (UI) y HTTP Basic (API)", "JWT; POST /api/auth/login del Entregable 1", "Simplicidad y compatibilidad con JMeter; se evita gestionar tokens."],
    ["D-06", "Cache de verificacion BCrypt con TTL (mejora G08)", "Bajar el costo de BCrypt; autenticacion sin estado con tokens", "Reduce CPU por solicitud sin debilitar el hash; el usuario se recarga siempre."],
    ["D-07", "H2 en archivo por defecto, PostgreSQL por perfil", "Solo PostgreSQL", "Ejecutar sin instalar nada; PostgreSQL disponible para produccion."],
    ["D-08", "El detalle del pedido no se edita; se anula si sigue PENDIENTE (CC-01)", "Edicion libre", "Resuelve el conflicto C-01 entre mesero y cocina."],
    ["D-09", "Pantallas del lado servidor (Thymeleaf)", "SPA con JavaScript", "Menos codigo, validacion unica y selectores estables para Selenium."],
], [1.2, 5.2, 3.6, 6.0], tam=8.5)

g.h(d, "7. Utilidad de los diagramas UML en este producto")
g.tabla(d, ["Diagrama", "Para que sirvio", "Utilidad (alta/media/baja)"], [
    ["Casos de uso", "Delimitar que hace cada rol y alinear con los RF", "Alta"],
    ["Clases", "Definir entidades, reglas y servicios; coherencia de nombres con el codigo", "Alta"],
    ["Estados del pedido", "Fijar las transiciones validas; es la especificacion de MaquinaEstados y de sus pruebas", "Alta"],
    ["Actividad con carriles", "Explicar el flujo completo entre roles y las validaciones (faltaba en el Entregable 1)", "Alta"],
    ["Secuencia", "Ver el orden de llamadas y transacciones criticas (alta de pedido y cobro)", "Alta"],
    ["Arquitectura / despliegue", "Ubicar capas y herramientas de prueba", "Media"],
    ["Modelo de datos (ER)", "Restricciones de unicidad e integridad", "Alta"],
], [3.5, 9.5, 3], tam=8.5)

g.h(d, "8. Trazabilidad requisito -> diseno -> codigo")
g.tabla(d, ["Requisito", "Caso de uso / vista", "Clase o servicio (paquete)", "Pantalla"], [
    ["RF-01, RF-02, RF-20", "Todos / seguridad", "config.SecurityConfig, ProveedorAutenticacionConCache", "login, acceso-denegado"],
    ["RF-08, RF-21", "CU-01", "service.PedidoService.crear", "pedido-nuevo"],
    ["RF-09", "CU-01", "domain.ValidadorPedido", "pedido-nuevo"],
    ["RF-10", "CU-01, CU-03", "domain.CalculadoraImportes", "pedido-nuevo, caja"],
    ["RF-12, RF-13, RF-14, RF-15", "CU-02", "domain.MaquinaEstados, PedidoService.cambiarEstado", "cocina, mesero"],
    ["RF-16, RF-17", "CU-03", "service.PagoService, domain.ValidadorPago", "caja"],
    ["RF-18, RF-22, RF-24", "Reportes", "service.ReporteService, AuditoriaService", "reportes"],
    ["RF-04, RF-05, RF-03", "Administracion", "service.CatalogoService, UsuarioService", "admin, usuarios"],
    ["RF-25 (CC-01)", "CU-02 alternativa A2", "MaquinaEstados (PENDIENTE->ANULADO), PedidoService", "mesero (boton Anular)"],
], [3.6, 3, 6.2, 3.2], tam=8.5)

g.h(d, "9. Revision del SDD contra la referencia (IEEE 1016)")
g.tabla(d, ["Criterio de la referencia", "Estado", "Evidencia"], [
    ["Identificacion de interesados y preocupaciones", "Cumplido", "Seccion 2"],
    ["Vistas de diseno (contexto, estructura, comportamiento, informacion, interfaz)", "Cumplido", "Seccion 3 y 5"],
    ["Decisiones de diseno con alternativas y justificacion", "Cumplido", "Seccion 6"],
    ["Diagrama de casos de uso, de clases y de comportamiento de proceso critico", "Cumplido", "Figuras 2, 3, 4, 5"],
    ["Al menos tres casos de uso con precondiciones, flujo, alternativas, excepciones y poscondiciones", "Cumplido", "Seccion 4 (CU-01..CU-03)"],
    ["Mockups de las pantallas", "Cumplido", "Seccion 5 (6 mockups editables)"],
    ["Coherencia de nombres entre reglas, clases, tablas y pantallas", "Cumplido", "Seccion 8; verificado contra el codigo en r2-r6"],
    ["Interfaces externas", "Cumplido (sin interfaces externas)", "Servicio de pago simulado; ver ERS 2.3"],
    ["Diseno de la logica de excepciones/seguridad de datos", "Parcial", "Seguridad cubierta; cifrado en transito pendiente (solo laboratorio local)"],
    ["Revision formal por pares con acta", "Pendiente", "Falta acta firmada de revision"],
], [8, 3, 5], tam=8.5)

g.guardar(d, Path(__file__).parent / "G03_SDD_SaborPedidos.docx")
