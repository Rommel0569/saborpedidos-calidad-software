# -*- coding: utf-8 -*-
"""Contenido del Artefacto Catálogo de Requisitos de SaborPedidos (educción -> ilación -> especificación).
Describe el comportamiento real del código v1.0.0; lo no implementado figura como Pendiente."""

FECHA = "27/11/2026"

AUTORES = [("AUT-0001", "Chambi Velasquez Rommel Abraham"), ("AUT-0002", "Chura Monroy Daniel Wilston"),
           ("AUT-0003", "Martell Villanueva Gabriela Vanessa"), ("AUT-0004", "Soncco Mamani Max Junior")]

ACTORES = [("ACT-0001", "Administrador", "Gestiona usuarios, productos, mesas, reportes y auditoría.", "ADMIN"),
           ("ACT-0002", "Mesero", "Registra, entrega y anula pedidos.", "MESERO"),
           ("ACT-0003", "Cocina", "Prepara pedidos y avisa que están listos.", "COCINA"),
           ("ACT-0004", "Cajero", "Registra el cobro y cierra el pedido.", "CAJERO")]
NOMBRE_ROL = {a[0]: a[3] for a in ACTORES}

FUENTES = [("FUE-0001", "Documento", "Entregable 1 del equipo: propuesta del sistema y análisis del escenario."),
           ("FUE-0002", "Entrevista y cuestionario", "Administrador (usuario representado por Rommel Chambi), 24/11/2026."),
           ("FUE-0003", "Entrevista y cuestionario", "Mesero (usuario representado por Gabriela Martell), 24/11/2026."),
           ("FUE-0004", "Entrevista y cuestionario", "Cocina (usuario representado por Daniel Chura), 24/11/2026."),
           ("FUE-0005", "Entrevista y cuestionario", "Cajero (usuario representado por Max Soncco), 24/11/2026.")]

TOASTS = {
    "TST-001": "Credenciales invalidas", "TST-002": "Sesion cerrada correctamente",
    "TST-003": "Acceso denegado: Su rol no tiene permiso para realizar esta operacion (HTTP 403).",
    "TST-004": "Usuario creado", "TST-005": "Usuario actualizado",
    "TST-006": "Datos de usuario incompletos (clave minima de 6 caracteres)", "TST-007": "El usuario ya existe",
    "TST-008": "El usuario no existe", "TST-009": "Producto creado", "TST-010": "Producto actualizado",
    "TST-011": "El nombre del producto es obligatorio", "TST-012": "El precio debe ser mayor que cero",
    "TST-013": "La categoria es obligatoria", "TST-014": "El precio no es un numero valido",
    "TST-015": "El producto no existe", "TST-016": "Mesa {numero} creada",
    "TST-017": "El numero de mesa debe ser positivo", "TST-018": "Ya existe la mesa {numero}",
    "TST-019": "La mesa seleccionada no esta disponible", "TST-020": "Pedido #{id} registrado. Total S/ {total}",
    "TST-021": "Las cantidades deben ser numeros enteros", "TST-022": "El pedido debe contener al menos un producto",
    "TST-023": "La cantidad debe ser un entero estrictamente positivo", "TST-024": "La cantidad maxima por producto es 50",
    "TST-025": "El producto '{nombre}' esta inactivo", "TST-026": "La mesa no existe",
    "TST-027": "La mesa {numero} ya tiene un pedido abierto", "TST-028": "Pedido #{id} actualizado a {estado}",
    "TST-029": "Pedido #{id} entregado", "TST-030": "Pedido #{id} anulado. Mesa liberada",
    "TST-031": "El pedido {id} no existe", "TST-032": "El pedido esta cerrado o anulado y no admite cambios",
    "TST-033": "El cierre solo se produce al registrar el cobro",
    "TST-034": "Solo se puede anular un pedido PENDIENTE (estado actual: {estado})",
    "TST-035": "Transicion no permitida: {actual} -> {destino} (el siguiente estado valido es {siguiente})",
    "TST-036": "El rol {rol} no puede registrar el estado {destino}",
    "TST-037": "Pedido #{id} cobrado y cerrado. Mesa liberada", "TST-038": "Cambio a entregar: S/ {cambio}",
    "TST-039": "El monto recibido no es un numero valido", "TST-040": "Solo caja puede registrar pagos",
    "TST-041": "El pedido no existe", "TST-042": "El pedido ya fue cobrado y cerrado",
    "TST-043": "Solo se puede cobrar un pedido entregado", "TST-044": "El monto recibido debe ser mayor que cero",
    "TST-045": "Monto insuficiente: el total es {total}", "TST-046": "Debe indicar las fechas desde y hasta",
    "TST-047": "La fecha inicial no puede ser posterior a la final",
}

# ---------------------------------------------------------------- Interfaces
# (codigo, nombre, imagen (captura real) o None si es wireframe propuesto, actor, [(codigo elemento, descripcion, id en el HTML)])
IGUS = [
    ("IGU-01", "Inicio de sesión", "01_login.png", "Todos", [
        ("IGU-01-IP-01", "Usuario", "username"), ("IGU-01-IP-02", "Contraseña", "password"),
        ("IGU-01-BT-01", "Ingresar", "btn-login")]),
    ("IGU-02", "Menú lateral (común a las pantallas autenticadas)", "02_mesero_tablero.png", "Todos", [
        ("IGU-02-BT-01", "Opciones de menú según el rol", "menu-nav"), ("IGU-02-LB-01", "Usuario y rol actual", "usuario-actual / rol-actual"),
        ("IGU-02-BT-02", "Cerrar sesión", "btn-logout")]),
    ("IGU-03", "Mesas y pedidos", "07_mesero_listo_para_entregar.png", "Mesero", [
        ("IGU-03-LB-01", "Estado de cada mesa (Libre / Ocupada)", "estado-mesa-{n}"),
        ("IGU-03-BT-01", "Nuevo pedido (solo en mesas libres)", "btn-nuevo-{n}"),
        ("IGU-03-TB-01", "Pedidos en curso", "tabla-pedidos"),
        ("IGU-03-BT-02", "Confirmar entrega (solo pedidos Listos)", "btn-entregar-{id}"),
        ("IGU-03-BT-03", "Anular pedido (solo pedidos Pendientes)", "btn-anular-{id}")]),
    ("IGU-04", "Nuevo pedido", "03_nuevo_pedido.png", "Mesero", [
        ("IGU-04-LB-01", "Título con el número de mesa", "titulo-pedido"),
        ("IGU-04-IP-01", "Cantidad por producto", "cantidad-{id}"),
        ("IGU-04-BT-01", "Confirmar pedido", "btn-confirmar"), ("IGU-04-BT-02", "Cancelar", "btn-cancelar")]),
    ("IGU-05", "Bandeja de cocina", "05_cocina_pendiente.png", "Cocina", [
        ("IGU-05-TB-01", "Pedidos pendientes y en preparación, por orden de llegada", "tabla-cocina"),
        ("IGU-05-BT-01", "Iniciar preparación", "btn-iniciar-{id}"), ("IGU-05-BT-02", "Marcar listo", "btn-listo-{id}")]),
    ("IGU-06", "Caja", "08_caja_cobro.png", "Cajero", [
        ("IGU-06-TB-01", "Pedidos entregados pendientes de cobro", "tabla-caja"),
        ("IGU-06-LB-01", "Total del pedido", "total-{id}"), ("IGU-06-IP-01", "Monto recibido", "recibido-{id}"),
        ("IGU-06-BT-01", "Cobrar y cerrar", "btn-cobrar-{id}"), ("IGU-06-LB-02", "Cambio a entregar", "msg-cambio")]),
    ("IGU-07", "Menú y mesas", "10_admin_menu_mesas.png", "Administrador", [
        ("IGU-07-IP-01", "Nombre del producto", "nombre"), ("IGU-07-IP-02", "Precio (S/)", "precio"),
        ("IGU-07-IP-03", "Categoría", "categoria"), ("IGU-07-BT-01", "Guardar producto", "btn-guardar-producto"),
        ("IGU-07-TB-01", "Lista de productos", "tabla-productos"), ("IGU-07-BT-02", "Activar / Desactivar producto", "btn-toggle-{id}"),
        ("IGU-07-IP-04", "Número de mesa", "numero"), ("IGU-07-BT-03", "Crear mesa", "btn-crear-mesa")]),
    ("IGU-08", "Usuarios", "11_admin_usuarios.png", "Administrador", [
        ("IGU-08-IP-01", "Usuario", "u-username"), ("IGU-08-IP-02", "Nombre", "u-nombre"),
        ("IGU-08-IP-03", "Contraseña", "u-password"), ("IGU-08-IP-04", "Rol", "u-rol"),
        ("IGU-08-BT-01", "Crear usuario", "btn-crear-usuario"), ("IGU-08-TB-01", "Lista de usuarios", "tabla-usuarios"),
        ("IGU-08-BT-02", "Activar / Desactivar (no disponible para admin)", "(botón de fila)")]),
    ("IGU-09", "Reportes y auditoría", "12_admin_reportes_auditoria.png", "Administrador", [
        ("IGU-09-IP-01", "Fecha desde", "desde"), ("IGU-09-IP-02", "Fecha hasta", "hasta"),
        ("IGU-09-BT-01", "Consultar", "btn-consultar"), ("IGU-09-BT-02", "Exportar CSV", "btn-csv"),
        ("IGU-09-LB-01", "Pedidos cerrados", "rep-cantidad"), ("IGU-09-LB-02", "Total de ventas", "rep-total"),
        ("IGU-09-TB-01", "Auditoría: últimos 50 eventos", "tabla-auditoria")]),
    ("IGU-10", "Acceso denegado", "13_acceso_denegado.png", "Todos", [
        ("IGU-10-LB-01", "Título del aviso", "titulo-denegado"), ("IGU-10-BT-01", "Volver al inicio", "btn-inicio")]),
    ("IGU-11", "Modificar rol de usuario (propuesta)", None, "Administrador", [
        ("IGU-11-LB-01", "Usuario seleccionado", "-"), ("IGU-11-IP-01", "Nuevo rol", "-"),
        ("IGU-11-BT-01", "Guardar cambios", "-"), ("IGU-11-BT-02", "Cancelar", "-")]),
    ("IGU-12", "Modificar producto (propuesta)", None, "Administrador", [
        ("IGU-12-IP-01", "Nombre", "-"), ("IGU-12-IP-02", "Precio (S/)", "-"), ("IGU-12-IP-03", "Categoría", "-"),
        ("IGU-12-BT-01", "Guardar cambios", "-"), ("IGU-12-BT-02", "Cancelar", "-")]),
    ("IGU-13", "Categorías (propuesta)", None, "Administrador", [
        ("IGU-13-IP-01", "Nombre de la categoría", "-"), ("IGU-13-BT-01", "Crear categoría", "-"),
        ("IGU-13-TB-01", "Lista de categorías", "-"), ("IGU-13-BT-02", "Activar / Desactivar", "-")]),
    ("IGU-14", "Consulta de pedidos e historial (propuesta)", None, "Administrador, Mesero", [
        ("IGU-14-IP-01", "Estado", "-"), ("IGU-14-IP-02", "Mesa", "-"), ("IGU-14-BT-01", "Buscar", "-"),
        ("IGU-14-TB-01", "Pedidos encontrados", "-"), ("IGU-14-BT-02", "Ver historial", "-"),
        ("IGU-14-TB-02", "Historial de estados del pedido", "-")]),
]

WIREFRAMES = {
    "IGU-11": """{+
<b>Modificar rol de usuario
--
Usuario | <b>mesero1
Nuevo rol | ^CAJERO       ^
--
[Guardar cambios] | [Cancelar]
}""",
    "IGU-12": """{+
<b>Modificar producto
--
Nombre | "Lomo saltado     "
Precio (S/) | "28.90   "
Categoría | ^Fondos        ^
--
[Guardar cambios] | [Cancelar]
}""",
    "IGU-13": """{+
<b>Categorías
--
{ Nombre | "                " | [Crear categoría] }
--
{#
<b>Categoría | <b>Productos | <b>Estado | <b>Acción
Entradas | 2 | Activa | [Desactivar]
Fondos | 4 | Activa | [Desactivar]
Bebidas | 3 | Activa | [Desactivar]
}
}""",
    "IGU-14": """{+
<b>Consulta de pedidos
--
{ Estado | ^Todos     ^ | Mesa | ^Todas ^ | [Buscar] }
--
{#
<b>Pedido | <b>Mesa | <b>Estado | <b>Total | <b>Acción
12 | 3 | Listo | 62.80 | [Ver historial]
11 | 1 | Cerrado | 34.00 | [Ver historial]
}
--
<b>Historial del pedido 12
{#
<b>Fecha y hora | <b>Desde | <b>Hasta | <b>Usuario
12:01 | - | Pendiente | mesero1
12:05 | Pendiente | En preparación | cocina1
12:19 | En preparación | Listo | cocina1
}
}""",
}

# ---------------------------------------------------------------- Educciones
# riesgo = (descripcion, probabilidad, impacto 1-5, costo por error S/, estado, plan de mitigacion)
E = []


def edu(cod, nombre, autor, actores, fuentes, desc, imp, estado, coment, riesgo):
    E.append(dict(cod=cod, nombre=nombre, autor=autor, actores=actores, fuentes=fuentes, desc=desc, imp=imp,
                  estado=estado, coment=coment, riesgo=riesgo))


edu("EDU-0001", "Gestión de accesos", "AUT-0001", "ACT-0001, ACT-0002, ACT-0003, ACT-0004", "FUE-0001, FUE-0002, FUE-0005",
    "El restaurante necesita que solo el personal autorizado ingrese al sistema y que cada persona vea y ejecute únicamente las operaciones de su función: iniciar sesión, operar según su rol y cerrar sesión.",
    "Vital", "Completado", "El administrador indicó que solo él debe cambiar precios y productos; el cajero no debe poder alterar el detalle del pedido (cuestionario, ítem 4).",
    ("Que una persona ejecute operaciones que no corresponden a su función.", "MB", 5, 300, "Resuelto", "Verificar el rol en el servidor en cada ruta y en las reglas de negocio; pruebas de seguridad."))
edu("EDU-0002", "Gestión de usuarios", "AUT-0002", "ACT-0001", "FUE-0001, FUE-0002",
    "El administrador necesita registrar, consultar, modificar (reasignar rol) y dar de baja a las cuentas del personal.",
    "Importante", "Pendiente", "Registro, consulta y activación/desactivación implementados. La modificación (reasignación de rol) está pendiente.",
    ("Que un trabajador que cambió de función conserve permisos que ya no le corresponden.", "MB", 4, 200, "En proceso", "Implementar la reasignación de rol; mientras tanto, desactivar la cuenta y crear otra."))
edu("EDU-0003", "Gestión de productos y menú", "AUT-0003", "ACT-0001, ACT-0002", "FUE-0001, FUE-0002, FUE-0004",
    "El restaurante necesita mantener su carta: registrar, consultar, modificar y dar de baja productos, organizarlos por categoría y mostrar al mesero solo los disponibles.",
    "Vital", "Pendiente", "Precios y productos cambian 1 o 2 veces al mes (entrevista). Cocina pidió marcar productos agotados: hoy se cubre desactivando el producto. Faltan la modificación y las categorías como entidad.",
    ("Que se venda un producto con precio desactualizado o que ya no está disponible.", "M", 4, 150, "En proceso", "Ocultar productos inactivos (hecho) e implementar la edición de productos (pendiente)."))
edu("EDU-0004", "Gestión de mesas", "AUT-0004", "ACT-0001, ACT-0002", "FUE-0001, FUE-0002, FUE-0003",
    "El restaurante necesita registrar sus mesas y conocer en todo momento cuáles están libres u ocupadas.",
    "Vital", "Completado", "El mesero indicó que 2 o 3 veces por semana dos meseros atienden la misma mesa por no conocer su estado.",
    ("Que dos meseros registren pedidos para la misma mesa.", "M", 4, 80, "Resuelto", "Estado persistido, bloqueo de la fila al crear el pedido y prueba de concurrencia."))
edu("EDU-0005", "Gestión de pedidos", "AUT-0001", "ACT-0002", "FUE-0001, FUE-0003, FUE-0005",
    "El restaurante necesita registrar, validar, calcular, consultar y anular los pedidos de cada mesa, sin duplicados ni errores de suma.",
    "Vital", "Completado", "El cajero indicó que el cálculo manual genera descuadres. Las observaciones por producto (sin ají, punto de cocción) quedan como requisito candidato.",
    ("Que un pedido se registre incompleto, duplicado o con un total erróneo.", "M", 5, 100, "Resuelto", "Transacción única, validaciones, aritmética decimal y clave de operación."))
edu("EDU-0006", "Preparación y entrega", "AUT-0002", "ACT-0002, ACT-0003", "FUE-0001, FUE-0003, FUE-0004",
    "Cocina y sala necesitan seguir el avance de cada pedido (pendiente, en preparación, listo, entregado) en el orden correcto y saber quién hizo cada cambio.",
    "Vital", "Completado", "Hoy el aviso de pedido listo es verbal y se pierde. El aviso automático queda como requisito candidato.",
    ("Que un pedido avance fuera de orden o no quede constancia de quién lo cambió.", "MB", 4, 80, "Resuelto", "Máquina de estados única e historial por cada transición."))
edu("EDU-0007", "Cobro y cierre", "AUT-0003", "ACT-0004", "FUE-0001, FUE-0005",
    "El cajero necesita registrar el cobro de un pedido entregado, calcular el cambio, cerrar el pedido y liberar la mesa.",
    "Vital", "Completado", "Propinas, pagos partidos y otras formas de pago (Yape/Plin, tarjeta) son frecuentes según el cajero; quedan como requisitos candidatos fuera de esta versión.",
    ("Cobro duplicado, por monto insuficiente o mesa que queda ocupada tras cobrar.", "MB", 5, 200, "Resuelto", "Validación del cobro y cierre en una sola transacción."))
edu("EDU-0008", "Reportes y auditoría", "AUT-0004", "ACT-0001", "FUE-0001, FUE-0002, FUE-0005",
    "El administrador necesita consultar las ventas por fechas, exportarlas y revisar las acciones del personal.",
    "Importante", "Completado", "El administrador revisa las ventas del día y desea auditar anulaciones y cambios de estado. Los platos más vendidos y las ventas por forma de pago quedan como candidatos.",
    ("Decisiones tomadas con cifras incompletas o imposibilidad de reconstruir una acción.", "B", 3, 120, "Resuelto", "Reporte calculado desde los pagos y auditoría sin opción de edición."))

# ---------------------------------------------------------------- Ilaciones y especificaciones
I = []


def ila(cod, nombre, edu_, rf, actor, autor, fuentes, trigger, igu, tablas, pre, pasos, post, igus, imp, estado, coment, pseudo,
        r_ila, r_esp, prueba, tipo, pruebas):
    I.append(dict(cod=cod, nombre=nombre, edu=edu_, rf=rf, actor=actor, autor=autor, fuentes=fuentes, trigger=trigger,
                  igu=igu, tablas=tablas, pre=pre, pasos=pasos, post=post, igus=igus, imp=imp, estado=estado,
                  coment=coment, pseudo=pseudo.strip("\n"), r_ila=r_ila, r_esp=r_esp, prueba=prueba, tipo=tipo, pruebas=pruebas))


# ---- EDU-0001
ila("ILA-0001", "Inicio de sesión", "EDU-0001", "RF-01", "ACT-0001, ACT-0002, ACT-0003, ACT-0004", "AUT-0001", "FUE-0001",
    None, "IGU-01", ["usuarios"], [],
    ["El sistema muestra IGU-01.",
     "El usuario ingresa:", "- IGU-01-IP-01: Usuario (*obligatorio)", "- IGU-01-IP-02: Contraseña (*obligatorio)",
     "El usuario selecciona Ingresar (IGU-01-BT-01).",
     "El sistema busca el usuario en la tabla usuarios y comprueba que esté activo.",
     "El sistema compara la contraseña con el hash BCrypt almacenado.",
     "Si el usuario no existe, está inactivo o la contraseña no coincide, el sistema muestra TST-001 sin indicar cuál dato falló.",
     "Si los datos son correctos, el sistema crea la sesión (30 minutos de inactividad).",
     "El sistema redirige según el rol: Administrador a IGU-07, Mesero a IGU-03, Cocina a IGU-05, Cajero a IGU-06."],
    ["El usuario queda autenticado con su rol, o permanece en IGU-01 sin sesión.", "No se modifica ningún registro."],
    "IGU-01, IGU-03, IGU-05, IGU-06, IGU-07", "Vital", "Completado", "El mensaje es genérico para no revelar qué usuarios existen.",
    """
INICIO
  strUsuario := GET_TEXT(IGU-01-IP-01)
  strClave   := GET_TEXT(IGU-01-IP-02)
  CLICK_BUTTON(IGU-01-BT-01)
  usr := db.QueryOne("SELECT * FROM usuarios WHERE username = ?", strUsuario)
  IF usr = NULO OR usr.activo = FALSO OR NOT BCRYPT_VERIFICA(strClave, usr.password_hash) THEN
      SHOW_TOAST("TST-001")                 // mensaje generico
      REDIRECT(IGU-01)
  ELSE
      CREAR_SESION(usr.username, usr.rol)   // expira a los 30 min de inactividad
      SEGUN usr.rol HACER
          "ADMIN"  : REDIRECT(IGU-07)
          "MESERO" : REDIRECT(IGU-03)
          "COCINA" : REDIRECT(IGU-05)
          "CAJERO" : REDIRECT(IGU-06)
      FIN SEGUN
  END IF
FIN""",
    ("Intentos repetidos de adivinar contraseñas, sin bloqueo de cuenta.", "M", 4, 300, "En proceso", "Añadir bloqueo temporal tras varios intentos fallidos (no implementado)."),
    ("La memoria temporal de autenticación podría aceptar una cuenta ya desactivada.", "B", 5, 200, "Resuelto", "La memoria temporal revalida estado y hash en cada solicitud (pruebas PU-53 a PU-58)."),
    "Verificar acceso correcto por rol, rechazo genérico de credenciales inválidas y rechazo de usuarios inactivos.", "T-003, T-004",
    ["SE-01", "SE-02", "SG-04", "PU-54", "PU-55"])
ila("ILA-0002", "Autorización de operaciones por rol", "EDU-0001", "RF-02", "ACT-0001, ACT-0002, ACT-0003, ACT-0004", "AUT-0001", "FUE-0001, FUE-0005",
    None, "IGU-02", ["usuarios"], ["Existe una sesión o credenciales enviadas con la solicitud."],
    ["El sistema recibe una solicitud a una pantalla o a la API.",
     "Si la solicitud no está autenticada, el sistema envía a IGU-01 (pantallas) o responde 401 (API).",
     "El sistema compara el rol del usuario con el rol exigido por la ruta.",
     "Si el rol no corresponde, el sistema muestra IGU-10 con TST-003 y no modifica datos.",
     "Si el rol corresponde, el sistema ejecuta la operación y las reglas de negocio vuelven a comprobar el rol en los cambios de estado y cobros.",
     "El menú IGU-02 muestra solo las opciones del rol."],
    ["La operación se ejecuta únicamente cuando el rol está autorizado.", "Una solicitud rechazada no altera ningún dato."],
    "IGU-01, IGU-02-BT-01, IGU-02-LB-01, IGU-10", "Vital", "Completado",
    "Rutas: /admin (Administrador), /mesero (Mesero), /cocina (Cocina), /caja (Cajero).",
    """
INICIO
  req := SOLICITUD_RECIBIDA()
  IF NOT AUTENTICADO(req) THEN
      IF req.ruta EMPIEZA_CON "/api/" THEN RESPONDER(401) ELSE REDIRECT(IGU-01) END IF
  ELSE
      rolExigido := REGLA_DE_ACCESO(req.ruta, req.metodo)
      IF rolExigido != NULO AND req.usuario.rol != rolExigido THEN
          RESPONDER(403)
          MOSTRAR(IGU-10)
          SHOW_TOAST("TST-003")
      ELSE
          EJECUTAR(req)        // las reglas de dominio revalidan el rol
      END IF
  END IF
FIN""",
    ("Una ruta nueva queda sin regla de acceso por rol.", "MB", 5, 300, "En proceso", "Revisar las reglas en cada cambio y ampliar SeguridadApiIT; hoy toda ruta exige al menos autenticación."),
    ("Validar el permiso solo en la pantalla permitiría saltarlo con una solicitud directa.", "B", 5, 300, "Resuelto", "Validación en el servidor, comprobada con solicitudes directas (SG-01 a SG-03)."),
    "Verificar que las rutas restringidas respondan 401/403 sin modificar datos y que los roles autorizados sí accedan.", "T-004",
    ["SE-03", "SG-01", "SG-02", "SG-03", "PU-13", "PU-39"])
ila("ILA-0003", "Cierre de sesión", "EDU-0001", "RF-20", "ACT-0001, ACT-0002, ACT-0003, ACT-0004", "AUT-0001", "FUE-0001",
    "IGU-02-BT-02", "IGU-02", [], [],
    ["El usuario selecciona Cerrar sesión (IGU-02-BT-02).", "El sistema invalida la sesión.",
     "El sistema muestra IGU-01 con TST-002.", "Si luego se pide una pantalla protegida, el sistema exige iniciar sesión otra vez."],
    ["La sesión queda invalidada.", "No se modifica ningún registro."], "IGU-02-BT-02, IGU-01", "Vital", "Completado", "",
    """
INICIO
  CLICK_BUTTON(IGU-02-BT-02)
  INVALIDAR_SESION(sesionActual)
  REDIRECT(IGU-01)
  SHOW_TOAST("TST-002")
FIN""",
    ("El usuario olvida cerrar sesión en un equipo compartido.", "M", 3, 100, "Resuelto", "La sesión expira tras 30 minutos de inactividad."),
    ("La sesión sigue siendo válida después de salir.", "B", 4, 100, "Resuelto", "Invalidación en el servidor, verificada por SE-09."),
    "Verificar que tras cerrar sesión una ruta protegida vuelva a exigir autenticación.", "T-003", ["SE-09"])

# ---- EDU-0002
ila("ILA-0004", "Registro de usuario", "EDU-0002", "RF-03", "ACT-0001", "AUT-0002", "FUE-0001, FUE-0002",
    "IGU-02-BT-01", "IGU-08", ["usuarios", "eventos_auditoria"], [],
    ["El sistema muestra IGU-08.", "El administrador ingresa:", "- IGU-08-IP-01: Usuario (*obligatorio)",
     "- IGU-08-IP-02: Nombre (*obligatorio)", "- IGU-08-IP-03: Contraseña (*obligatorio, mínimo 6 caracteres)",
     "- IGU-08-IP-04: Rol (*obligatorio)", "El administrador selecciona Crear usuario (IGU-08-BT-01).",
     "Si falta un dato o la contraseña es corta, el sistema muestra TST-006.",
     "Si el usuario ya existe en la tabla usuarios, el sistema muestra TST-007.",
     "El sistema guarda el usuario con la contraseña cifrada (BCrypt) y estado activo.",
     "El sistema registra el evento USUARIO_CREADO.", "El sistema muestra TST-004."],
    ["El usuario queda registrado y aparece en IGU-08-TB-01.", "La contraseña no se almacena en texto plano."],
    "IGU-08-IP-01, IGU-08-IP-02, IGU-08-IP-03, IGU-08-IP-04, IGU-08-BT-01, IGU-08-TB-01", "Importante", "Completado", "",
    """
INICIO
  strUsuario := GET_TEXT(IGU-08-IP-01)
  strNombre  := GET_TEXT(IGU-08-IP-02)
  strClave   := GET_TEXT(IGU-08-IP-03)
  enmRol     := GET_VALUE(IGU-08-IP-04)
  IF VACIO(strUsuario) OR VACIO(strNombre) OR LONGITUD(strClave) < 6 OR enmRol = NULO THEN
      SHOW_TOAST("TST-006")
  ELSE IF db.Exists("SELECT 1 FROM usuarios WHERE username = ?", strUsuario) THEN
      SHOW_TOAST("TST-007")
  ELSE
      INICIAR_TRANSACCION
        id := db.Insert("usuarios", TRIM(strUsuario), BCRYPT(strClave), TRIM(strNombre), enmRol, activo := VERDADERO)
        db.Insert("eventos_auditoria", actor, "USUARIO_CREADO", "Usuario", id, "rol=" + enmRol, AHORA())
      CONFIRMAR_TRANSACCION
      SHOW_TOAST("TST-004")
  END IF
FIN""",
    ("Contraseñas débiles elegidas por el personal.", "M", 3, 150, "En proceso", "Hoy solo se exige longitud mínima de 6; endurecer la política."),
    ("La contraseña queda legible en la base de datos.", "B", 5, 400, "Resuelto", "Hash BCrypt, verificado por PU-49 y SG-06."),
    "Verificar el alta con datos válidos, el rechazo de duplicados y datos incompletos, y el cifrado de la contraseña.", "T-001, T-004",
    ["PU-49", "PU-50", "SG-06"])
ila("ILA-0005", "Consulta de usuarios", "EDU-0002", "RF-03", "ACT-0001", "AUT-0002", "FUE-0001",
    "IGU-02-BT-01", "IGU-08", ["usuarios"], [],
    ["El administrador selecciona Usuarios en el menú (IGU-02-BT-01).",
     "El sistema lee la tabla usuarios.", "El sistema muestra IGU-08 con IGU-08-TB-01: usuario, nombre, rol y estado."],
    ["El administrador visualiza los usuarios.", "No se modifica ningún registro."], "IGU-08-TB-01", "Importante", "Completado",
    "Sin filtros de búsqueda en esta versión.",
    """
INICIO
  CLICK_BUTTON(IGU-02-BT-01)           // opcion "Usuarios"
  lstUsuarios := db.Query("SELECT * FROM usuarios")
  MOSTRAR(IGU-08)
  PARA CADA u EN lstUsuarios HACER
      AGREGAR_FILA(IGU-08-TB-01, u.username, u.nombre, u.rol, u.activo)
  FIN PARA
FIN""",
    ("Listado difícil de revisar si crece el número de cuentas.", "B", 2, 50, "En proceso", "Añadir búsqueda y paginación."),
    ("La consulta expone el hash de la contraseña.", "B", 4, 200, "Resuelto", "La pantalla solo muestra usuario, nombre, rol y estado."),
    "Verificar que el listado muestre los usuarios registrados y que solo el administrador acceda.", "T-001, T-004", ["PU-51", "SG-01"])
ila("ILA-0006", "Modificación del rol de un usuario", "EDU-0002", "RF-03", "ACT-0001", "AUT-0002", "FUE-0001",
    "IGU-08-TB-01", "IGU-11", ["usuarios", "eventos_auditoria"], ["El usuario a modificar existe."],
    ["El administrador selecciona un usuario en IGU-08-TB-01.", "El sistema muestra IGU-11 con el usuario (IGU-11-LB-01).",
     "El administrador elige el nuevo rol (IGU-11-IP-01).", "El administrador selecciona Guardar cambios (IGU-11-BT-01) o Cancelar (IGU-11-BT-02).",
     "Si el usuario no existe, el sistema muestra TST-008.", "El sistema actualiza el rol y registra el evento.", "El sistema muestra TST-005."],
    ["El usuario queda con el nuevo rol y sus permisos cambian en la siguiente solicitud."],
    "IGU-11-LB-01, IGU-11-IP-01, IGU-11-BT-01, IGU-11-BT-02", "Importante", "Pendiente",
    "NO IMPLEMENTADO en la v1.0.0: no existe la pantalla ni el servicio. IGU-11 es un wireframe propuesto.",
    """
// PROPUESTA: no implementada en la v1.0.0
INICIO
  idUsuario := GET_SELECTED(IGU-08-TB-01)
  enmRol    := GET_VALUE(IGU-11-IP-01)
  IF CLICK_BUTTON(IGU-11-BT-02) THEN
      REDIRECT(IGU-08)
  ELSE IF NOT db.Exists("SELECT 1 FROM usuarios WHERE id = ?", idUsuario) THEN
      SHOW_TOAST("TST-008")
  ELSE
      INICIAR_TRANSACCION
        db.Execute("UPDATE usuarios SET rol = ? WHERE id = ?", enmRol, idUsuario)
        db.Insert("eventos_auditoria", actor, "USUARIO_ROL_CAMBIADO", "Usuario", idUsuario, "rol=" + enmRol, AHORA())
      CONFIRMAR_TRANSACCION
      SHOW_TOAST("TST-005")
  END IF
FIN""",
    ("No poder corregir un rol obliga a crear cuentas duplicadas.", "MA", 3, 80, "En proceso", "Implementar la funcionalidad en la siguiente versión."),
    ("El administrador se quita a sí mismo su rol y deja el sistema sin administrador.", "MB", 5, 300, "En proceso", "Impedir cambiar el rol del último administrador."),
    "Por definir al implementar: cambio de rol, usuario inexistente y último administrador.", "Pendiente", [])
ila("ILA-0007", "Activación y desactivación de usuarios", "EDU-0002", "RF-03", "ACT-0001", "AUT-0002", "FUE-0001",
    "IGU-08-BT-02", "IGU-08", ["usuarios", "eventos_auditoria"], ["El usuario seleccionado no es la cuenta admin."],
    ["El administrador selecciona Activar o Desactivar (IGU-08-BT-02) en la fila del usuario.",
     "Si el usuario no existe, el sistema muestra TST-008.", "El sistema cambia el estado activo del usuario (eliminación lógica).",
     "El sistema registra el evento USUARIO_ACTIVADO o USUARIO_DESACTIVADO.", "El sistema muestra TST-005."],
    ["El estado queda guardado; un usuario inactivo no puede iniciar sesión.", "El historial del usuario se conserva."],
    "IGU-08-BT-02, IGU-08-TB-01", "Importante", "Completado",
    "No se eliminan registros. La protección de la cuenta admin está solo en la pantalla.",
    """
INICIO
  idUsuario := ID_DE_FILA(IGU-08-TB-01)
  blnActivo := GET_VALUE(IGU-08-BT-02)
  usr := db.FindById("usuarios", idUsuario)
  IF usr = NULO THEN
      SHOW_TOAST("TST-008")
  ELSE
      INICIAR_TRANSACCION
        db.Execute("UPDATE usuarios SET activo = ? WHERE id = ?", blnActivo, idUsuario)
        db.Insert("eventos_auditoria", actor,
                  SI(blnActivo, "USUARIO_ACTIVADO", "USUARIO_DESACTIVADO"), "Usuario", idUsuario, "OK", AHORA())
      CONFIRMAR_TRANSACCION
      SHOW_TOAST("TST-005")
  END IF
FIN""",
    ("Desactivar por error a un trabajador en pleno turno.", "MB", 3, 80, "Resuelto", "La acción es reversible con el mismo botón y queda auditada."),
    ("Una solicitud directa desactiva la cuenta admin.", "B", 4, 200, "En proceso", "Añadir la regla en el servicio, no solo en la pantalla."),
    "Verificar que la desactivación persista y que el usuario desactivado no pueda autenticarse.", "T-001, T-004", ["PU-51", "SG-04"])

# ---- EDU-0003
ila("ILA-0008", "Registro de producto", "EDU-0003", "RF-04", "ACT-0001", "AUT-0003", "FUE-0002",
    "IGU-02-BT-01", "IGU-07", ["productos", "eventos_auditoria"], [],
    ["El sistema muestra IGU-07.", "El administrador ingresa:", "- IGU-07-IP-01: Nombre (*obligatorio)",
     "- IGU-07-IP-02: Precio en soles (*obligatorio, admite coma o punto)", "- IGU-07-IP-03: Categoría (*obligatorio)",
     "El administrador selecciona Guardar producto (IGU-07-BT-01).", "Si el precio no es un número, el sistema muestra TST-014.",
     "Si el nombre está vacío, el sistema muestra TST-011.", "Si el precio no es mayor que cero, el sistema muestra TST-012.",
     "Si la categoría está vacía, el sistema muestra TST-013.", "El sistema guarda el producto activo en la tabla productos.",
     "El sistema registra el evento PRODUCTO_CREADO.", "El sistema muestra TST-009."],
    ["El producto aparece en IGU-07-TB-01 y se ofrece en IGU-04."],
    "IGU-07-IP-01, IGU-07-IP-02, IGU-07-IP-03, IGU-07-BT-01, IGU-07-TB-01", "Vital", "Completado", "",
    """
INICIO
  strNombre    := GET_TEXT(IGU-07-IP-01)
  strPrecio    := REEMPLAZAR(TRIM(GET_TEXT(IGU-07-IP-02)), ",", ".")
  strCategoria := GET_TEXT(IGU-07-IP-03)
  IF NOT ES_DECIMAL(strPrecio) THEN
      SHOW_TOAST("TST-014")
  ELSE IF VACIO(strNombre) THEN
      SHOW_TOAST("TST-011")
  ELSE IF DECIMAL(strPrecio) <= 0 THEN
      SHOW_TOAST("TST-012")
  ELSE IF VACIO(strCategoria) THEN
      SHOW_TOAST("TST-013")
  ELSE
      INICIAR_TRANSACCION
        id := db.Insert("productos", TRIM(strNombre), DECIMAL(strPrecio), TRIM(strCategoria), activo := VERDADERO)
        db.Insert("eventos_auditoria", actor, "PRODUCTO_CREADO", "Producto", id, "OK", AHORA())
      CONFIRMAR_TRANSACCION
      SHOW_TOAST("TST-009")
  END IF
FIN""",
    ("Registrar dos veces el mismo producto.", "M", 2, 50, "En proceso", "Añadir restricción de nombre único (no implementada)."),
    ("Un precio negativo o cero distorsiona las ventas.", "B", 4, 150, "Resuelto", "Validación en el servicio (PU-45)."),
    "Verificar el alta válida y el rechazo de nombre vacío, precio no positivo o sin categoría.", "T-001, T-003", ["PU-44", "PU-45", "SE-11"])
ila("ILA-0009", "Consulta de productos y menú activo", "EDU-0003", "RF-07", "ACT-0001, ACT-0002", "AUT-0003", "FUE-0001, FUE-0003",
    "IGU-03-BT-01", "IGU-04", ["productos"], [],
    ["El mesero abre un pedido nuevo (IGU-03-BT-01) o el administrador entra a Menú y mesas.",
     "Para el mesero, el sistema obtiene solo los productos activos, ordenados por categoría y nombre, y los muestra en IGU-04 con su precio.",
     "Para el administrador, el sistema obtiene todos los productos y los muestra en IGU-07-TB-01 con su estado."],
    ["La lista del mesero no incluye productos inactivos.", "No se modifica ningún registro."],
    "IGU-03-BT-01, IGU-04-IP-01, IGU-07-TB-01", "Vital", "Completado", "",
    """
INICIO
  IF sesion.rol = "MESERO" THEN
      lst := db.Query("SELECT * FROM productos WHERE activo = TRUE ORDER BY categoria, nombre")
      MOSTRAR(IGU-04, lst)
  ELSE IF sesion.rol = "ADMIN" THEN
      lst := db.Query("SELECT * FROM productos")
      MOSTRAR(IGU-07-TB-01, lst)
  END IF
FIN""",
    ("El mesero ofrece un producto agotado que sigue activo.", "M", 3, 60, "En proceso", "El administrador lo desactiva; evaluar que cocina pueda marcarlo como agotado."),
    ("Un producto inactivo aparece como seleccionable.", "B", 4, 60, "Resuelto", "Consulta filtrada y validación al confirmar (SE-06, PU-29)."),
    "Verificar que el menú ofrezca únicamente productos activos.", "T-001, T-003", ["PU-48", "SE-06"])
ila("ILA-0010", "Modificación de producto", "EDU-0003", "RF-04", "ACT-0001", "AUT-0003", "FUE-0002",
    "IGU-07-TB-01", "IGU-12", ["productos", "eventos_auditoria"], ["El producto a modificar existe."],
    ["El administrador selecciona un producto en IGU-07-TB-01.", "El sistema muestra IGU-12 con los datos actuales.",
     "El administrador cambia nombre (IGU-12-IP-01), precio (IGU-12-IP-02) o categoría (IGU-12-IP-03).",
     "El administrador selecciona Guardar cambios (IGU-12-BT-01) o Cancelar (IGU-12-BT-02).",
     "El sistema aplica las mismas validaciones del registro (TST-011, TST-012, TST-013, TST-014).",
     "El sistema actualiza el producto, registra el evento y muestra TST-010."],
    ["El producto queda actualizado.", "Los pedidos anteriores conservan el precio con el que se registraron."],
    "IGU-12-IP-01, IGU-12-IP-02, IGU-12-IP-03, IGU-12-BT-01, IGU-12-BT-02", "Vital", "Pendiente",
    "NO IMPLEMENTADO en la v1.0.0: no existe la pantalla ni el servicio. El precio histórico por detalle ya está implementado.",
    """
// PROPUESTA: no implementada en la v1.0.0
INICIO
  idProducto := GET_SELECTED(IGU-07-TB-01)
  strNombre    := GET_TEXT(IGU-12-IP-01)
  strPrecio    := REEMPLAZAR(TRIM(GET_TEXT(IGU-12-IP-02)), ",", ".")
  strCategoria := GET_TEXT(IGU-12-IP-03)
  IF CLICK_BUTTON(IGU-12-BT-02) THEN
      REDIRECT(IGU-07)
  ELSE IF NOT DATOS_VALIDOS(strNombre, strPrecio, strCategoria) THEN
      SHOW_TOAST(TOAST_DE_VALIDACION)     // TST-011 a TST-014
  ELSE
      INICIAR_TRANSACCION
        db.Execute("UPDATE productos SET nombre = ?, precio = ?, categoria = ? WHERE id = ?",
                   strNombre, DECIMAL(strPrecio), strCategoria, idProducto)
        db.Insert("eventos_auditoria", actor, "PRODUCTO_MODIFICADO", "Producto", idProducto, "OK", AHORA())
      CONFIRMAR_TRANSACCION
      SHOW_TOAST("TST-010")
  END IF
FIN""",
    ("No poder cambiar un precio obliga a duplicar productos.", "MA", 4, 100, "En proceso", "Implementar la edición en la siguiente versión."),
    ("Cambiar el precio altera el total de pedidos ya registrados.", "B", 5, 200, "Resuelto", "El detalle del pedido guarda su propio precio unitario."),
    "Por definir al implementar: edición válida, validaciones y conservación del precio histórico.", "Pendiente", [])
ila("ILA-0011", "Activación y desactivación de productos", "EDU-0003", "RF-04", "ACT-0001", "AUT-0003", "FUE-0002, FUE-0004",
    "IGU-07-BT-02", "IGU-07", ["productos", "eventos_auditoria"], [],
    ["El administrador selecciona Activar o Desactivar (IGU-07-BT-02) en un producto.", "Si el producto no existe, el sistema muestra TST-015.",
     "El sistema cambia el estado del producto (eliminación lógica).", "El sistema registra el evento correspondiente.", "El sistema muestra TST-010."],
    ["Un producto inactivo deja de ofrecerse en IGU-04.", "El registro se conserva para el historial."],
    "IGU-07-BT-02, IGU-07-TB-01", "Vital", "Completado", "Es la forma actual de retirar un producto agotado.",
    """
INICIO
  idProducto := ID_DE_FILA(IGU-07-TB-01)
  blnActivo  := GET_VALUE(IGU-07-BT-02)
  p := db.FindById("productos", idProducto)
  IF p = NULO THEN
      SHOW_TOAST("TST-015")
  ELSE
      INICIAR_TRANSACCION
        db.Execute("UPDATE productos SET activo = ? WHERE id = ?", blnActivo, idProducto)
        db.Insert("eventos_auditoria", actor,
                  SI(blnActivo, "PRODUCTO_ACTIVADO", "PRODUCTO_DESACTIVADO"), "Producto", idProducto, "OK", AHORA())
      CONFIRMAR_TRANSACCION
      SHOW_TOAST("TST-010")
  END IF
FIN""",
    ("Olvidar reactivar un producto y perder ventas.", "M", 2, 60, "Resuelto", "El estado es visible en la lista del administrador."),
    ("Desactivar un producto borra su información en pedidos anteriores.", "B", 4, 100, "Resuelto", "Eliminación lógica (PU-46)."),
    "Verificar la desactivación y el error para un producto inexistente.", "T-001", ["PU-46"])
ila("ILA-0012", "Gestión de categorías", "EDU-0003", "RF-23", "ACT-0001", "AUT-0003", "FUE-0001",
    "IGU-02-BT-01", "IGU-13", ["categorias (propuesta)", "eventos_auditoria"], [],
    ["El sistema muestra IGU-13 con las categorías (IGU-13-TB-01).", "El administrador ingresa el nombre (IGU-13-IP-01) y selecciona Crear categoría (IGU-13-BT-01).",
     "Si el nombre está vacío, el sistema muestra TST-013.", "El sistema guarda la categoría activa.",
     "El administrador puede activar o desactivar una categoría (IGU-13-BT-02).", "El menú agrupa los productos por categoría activa."],
    ["Las categorías quedan registradas y asociadas a productos."], "IGU-13-IP-01, IGU-13-BT-01, IGU-13-TB-01, IGU-13-BT-02", "Importante", "Pendiente",
    "NO IMPLEMENTADO: en la v1.0.0 la categoría es un texto del producto. IGU-13 es un wireframe propuesto.",
    """
// PROPUESTA: no implementada en la v1.0.0
INICIO
  strCategoria := GET_TEXT(IGU-13-IP-01)
  IF CLICK_BUTTON(IGU-13-BT-01) THEN
      IF VACIO(strCategoria) THEN
          SHOW_TOAST("TST-013")
      ELSE
          db.Insert("categorias", TRIM(strCategoria), activa := VERDADERO)
      END IF
  ELSE IF CLICK_BUTTON(IGU-13-BT-02) THEN
      db.Execute("UPDATE categorias SET activa = NOT activa WHERE id = ?", GET_SELECTED(IGU-13-TB-01))
  END IF
  MOSTRAR(IGU-13-TB-01, db.Query("SELECT * FROM categorias ORDER BY nombre"))
FIN""",
    ("Categorías escritas de forma distinta dividen el menú.", "MA", 2, 40, "En proceso", "Convertir la categoría en entidad propia."),
    ("La migración deja productos sin categoría.", "MB", 3, 80, "En proceso", "Migrar los textos existentes antes de exigir la relación."),
    "Por definir al implementar: alta, baja lógica y agrupación del menú.", "Pendiente", [])

# ---- EDU-0004
ila("ILA-0013", "Registro de mesa", "EDU-0004", "RF-05", "ACT-0001", "AUT-0004", "FUE-0002",
    "IGU-02-BT-01", "IGU-07", ["mesas", "eventos_auditoria"], [],
    ["El sistema muestra IGU-07.", "El administrador ingresa el número de mesa (IGU-07-IP-04).", "El administrador selecciona Crear mesa (IGU-07-BT-03).",
     "Si el número no es positivo, el sistema muestra TST-017.", "Si la mesa ya existe, el sistema muestra TST-018.",
     "El sistema guarda la mesa como libre y registra el evento MESA_CREADA.", "El sistema muestra TST-016."],
    ["La mesa queda registrada con número único y estado Libre."], "IGU-07-IP-04, IGU-07-BT-03", "Vital", "Completado",
    "El ERS no pide modificar ni eliminar mesas.",
    """
INICIO
  intNumero := ENTERO(GET_TEXT(IGU-07-IP-04))
  CLICK_BUTTON(IGU-07-BT-03)
  IF intNumero <= 0 THEN
      SHOW_TOAST("TST-017")
  ELSE IF db.Exists("SELECT 1 FROM mesas WHERE numero = ?", intNumero) THEN
      SHOW_TOAST("TST-018")
  ELSE
      INICIAR_TRANSACCION
        id := db.Insert("mesas", intNumero, estado := "LIBRE")
        db.Insert("eventos_auditoria", actor, "MESA_CREADA", "Mesa", id, "OK", AHORA())
      CONFIRMAR_TRANSACCION
      SHOW_TOAST("TST-016")
  END IF
FIN""",
    ("Registrar una mesa con número equivocado sin poder corregirlo.", "MB", 2, 40, "En proceso", "Evaluar la edición y baja de mesas."),
    ("Un texto no numérico produce una página de error genérica.", "MB", 2, 40, "En proceso", "Validar el formato y mostrar un mensaje propio."),
    "Verificar el alta con número positivo y único.", "T-001", ["PU-47"])
ila("ILA-0014", "Consulta de disponibilidad de mesas", "EDU-0004", "RF-06", "ACT-0002", "AUT-0004", "FUE-0003",
    "IGU-02-BT-01", "IGU-03", ["mesas"], [],
    ["El sistema muestra IGU-03 con cada mesa y su estado (IGU-03-LB-01).", "El botón Nuevo pedido (IGU-03-BT-01) aparece solo en mesas libres.",
     "Si se solicita directamente un pedido para una mesa ocupada o inexistente, el sistema muestra TST-019."],
    ["El mesero conoce las mesas disponibles.", "No se modifica ningún registro."], "IGU-03-LB-01, IGU-03-BT-01", "Vital", "Completado",
    "El estado se actualiza al recargar la pantalla.",
    """
INICIO
  lstMesas := db.Query("SELECT * FROM mesas")
  PARA CADA m EN lstMesas HACER
      MOSTRAR(IGU-03-LB-01, m.numero, m.estado)
      IF m.estado = "LIBRE" THEN HABILITAR(IGU-03-BT-01, m.id) END IF
  FIN PARA
  IF CLICK_BUTTON(IGU-03-BT-01) THEN
      m := db.FindById("mesas", idMesa)
      IF m = NULO OR m.estado != "LIBRE" THEN
          SHOW_TOAST("TST-019")
          REDIRECT(IGU-03)
      ELSE
          REDIRECT(IGU-04)
      END IF
  END IF
FIN""",
    ("La pantalla queda desactualizada mientras otro mesero toma la mesa.", "M", 3, 60, "En proceso", "Actualización en tiempo real; hoy se revalida al confirmar."),
    ("Se permite elegir una mesa ocupada.", "B", 4, 80, "Resuelto", "Doble validación, comprobada con SE-06."),
    "Verificar que la mesa ocupada no se pueda seleccionar.", "T-003", ["SE-06", "SE-04"])

# ---- EDU-0005
ila("ILA-0015", "Registro de pedido", "EDU-0005", "RF-08", "ACT-0002", "AUT-0001", "FUE-0001, FUE-0003",
    "IGU-03-BT-01", "IGU-04", ["mesas", "productos", "pedidos", "detalles_pedido", "historial_estados", "eventos_auditoria"], ["La mesa seleccionada está libre."],
    ["El sistema muestra IGU-04 para la mesa (IGU-04-LB-01) y genera una clave de operación.",
     "El mesero ingresa la cantidad de cada producto (IGU-04-IP-01).", "El mesero selecciona Confirmar pedido (IGU-04-BT-01) o Cancelar (IGU-04-BT-02).",
     "El sistema valida los ítems (ILA-0016) y verifica la clave de operación (ILA-0018).",
     "El sistema bloquea la mesa; si no existe muestra TST-026 y si está ocupada muestra TST-027.",
     "El sistema calcula subtotales y total (ILA-0017).", "El sistema guarda el pedido y sus detalles y marca la mesa como ocupada, en una sola transacción.",
     "El sistema registra el historial (estado Pendiente) y el evento PEDIDO_CREADO.", "El sistema muestra TST-020 y vuelve a IGU-03."],
    ["Existe un pedido Pendiente con sus detalles y la mesa queda Ocupada.", "Si algo falla, no se guarda nada."],
    "IGU-03-BT-01, IGU-04-LB-01, IGU-04-IP-01, IGU-04-BT-01, IGU-04-BT-02", "Vital", "Completado", "Proceso P01.",
    """
INICIO
  IF CLICK_BUTTON(IGU-04-BT-02) THEN
      REDIRECT(IGU-03)
  ELSE IF CLICK_BUTTON(IGU-04-BT-01) THEN
      lstItems := ITEMS_CON_CANTIDAD_DISTINTA_DE_CERO(IGU-04-IP-01)
      INICIAR_TRANSACCION
        previo := db.QueryOne("SELECT * FROM pedidos WHERE clave_operacion = ?", strClave)
        IF previo != NULO THEN RETORNAR previo END IF
        VALIDAR_ITEMS(lstItems)                                  // ILA-0016
        mesa := db.QueryOne("SELECT * FROM mesas WHERE id = ? FOR UPDATE", idMesa)
        IF mesa = NULO THEN ABORTAR("TST-026") END IF
        IF mesa.estado != "LIBRE" THEN ABORTAR("TST-027") END IF
        pedido := NUEVO_PEDIDO(mesa, mesero, strClave, estado := "PENDIENTE")
        PARA CADA item EN lstItems HACER
            pedido.AGREGAR_DETALLE(item.producto, item.cantidad, item.producto.precio)
        FIN PARA
        pedido.total := CALCULAR_TOTAL(pedido.detalles)           // ILA-0017
        db.Execute("UPDATE mesas SET estado = 'OCUPADA' WHERE id = ?", mesa.id)
        db.Insert("pedidos", pedido) ; db.Insert("detalles_pedido", pedido.detalles)
        db.Insert("historial_estados", pedido.id, NULO, "PENDIENTE", mesero.username, AHORA())
        db.Insert("eventos_auditoria", mesero.username, "PEDIDO_CREADO", "Pedido", pedido.id, "OK total=" + pedido.total)
      CONFIRMAR_TRANSACCION
      SHOW_TOAST("TST-020")
      REDIRECT(IGU-03)
  END IF
FIN""",
    ("Dos meseros confirman pedidos para la misma mesa al mismo tiempo.", "M", 5, 80, "Resuelto", "Bloqueo de la fila de la mesa (CO-01: 20 intentos, 1 confirmado)."),
    ("Un fallo a mitad del registro deja un pedido parcial.", "MB", 5, 150, "En proceso", "Transacción única; falta una prueba con fallo inducido."),
    "Verificar el registro válido, el cálculo del total, la ocupación de la mesa y la concurrencia.", "T-001, T-002, T-003",
    ["PU-21", "PU-22", "PU-27", "PU-31", "SE-04", "CO-01"])
ila("ILA-0016", "Validación de los ítems del pedido", "EDU-0005", "RF-09", "ACT-0002", "AUT-0001", "FUE-0001",
    "IGU-04-BT-01", "IGU-04", ["productos"], [],
    ["El sistema recibe las cantidades de IGU-04-IP-01 al confirmar.", "Si una cantidad no es un número entero, el sistema muestra TST-021.",
     "Las cantidades vacías o en cero se ignoran.", "Si no queda ningún ítem, el sistema muestra TST-022.",
     "El sistema suma las cantidades repetidas de un mismo producto.", "Si un producto no existe, muestra TST-015; si está inactivo, TST-025.",
     "Si la cantidad es negativa, muestra TST-023; si supera 50, muestra TST-024."],
    ["Solo continúan ítems de productos activos con cantidades entre 1 y 50.", "Ante un error no se persiste nada."],
    "IGU-04-IP-01, IGU-04-BT-01", "Vital", "Completado", "Máximo de 50 unidades por producto.",
    """
FUNCION VALIDAR_ITEMS(lstTexto)
  lstItems := LISTA_VACIA
  PARA CADA (idProducto, strCantidad) EN lstTexto HACER
      IF NOT VACIO(strCantidad) THEN
          IF NOT ES_ENTERO(strCantidad) THEN ABORTAR("TST-021") END IF
          IF ENTERO(strCantidad) != 0 THEN lstItems.SUMAR(idProducto, ENTERO(strCantidad)) END IF
      END IF
  FIN PARA
  IF lstItems.VACIA THEN ABORTAR("TST-022") END IF
  PARA CADA item EN lstItems HACER
      p := db.FindById("productos", item.idProducto)
      IF p = NULO THEN ABORTAR("TST-015") END IF
      IF p.activo = FALSO THEN ABORTAR("TST-025") END IF
      IF item.cantidad <= 0 THEN ABORTAR("TST-023") END IF
      IF item.cantidad > 50 THEN ABORTAR("TST-024") END IF
  FIN PARA
  RETORNAR lstItems
FIN FUNCION""",
    ("Cantidades mal digitadas generan platos de más.", "M", 3, 60, "Resuelto", "Límite de 50 y validación de enteros positivos."),
    ("Un ítem inválido deja guardados los demás.", "B", 5, 100, "Resuelto", "Validación dentro de la transacción (PU-29, PU-30)."),
    "Verificar cantidades límite, no numéricas y productos inactivos o inexistentes.", "T-001, T-003",
    ["PU-18", "PU-19", "PU-20", "PU-28", "PU-29", "PU-30", "SE-05", "SG-05"])
ila("ILA-0017", "Cálculo de subtotales y total", "EDU-0005", "RF-10", "ACT-0002", "AUT-0001", "FUE-0001, FUE-0005",
    "IGU-04-BT-01", "IGU-04", ["pedidos", "detalles_pedido"], ["Los ítems ya fueron validados (ILA-0016)."],
    ["El sistema toma el precio actual de cada producto y lo guarda en el detalle.", "El sistema multiplica precio por cantidad con aritmética decimal y redondea a 2 decimales.",
     "El sistema suma los subtotales.", "El total se muestra en TST-020 y en IGU-03-TB-01."],
    ["El total del pedido es la suma exacta de cantidad por precio unitario."], "IGU-04-BT-01, IGU-03-TB-01", "Vital", "Completado",
    "Ejemplo: 2 x 28.90 + 1 x 5.00 = 62.80.",
    """
FUNCION CALCULAR_TOTAL(lstDetalles)
  IF lstDetalles.VACIA THEN ABORTAR("TST-022") END IF
  decTotal := DECIMAL("0.00")
  PARA CADA d EN lstDetalles HACER
      decSubtotal := REDONDEAR(d.precio_unitario * d.cantidad, 2, MITAD_ARRIBA)
      decTotal    := decTotal + decSubtotal
  FIN PARA
  RETORNAR REDONDEAR(decTotal, 2, MITAD_ARRIBA)
FIN FUNCION""",
    ("Totales mal sumados generan descuadres de caja.", "B", 5, 100, "Resuelto", "Cálculo automático con BigDecimal."),
    ("El uso de punto flotante introduce errores de céntimos.", "B", 4, 100, "Resuelto", "Prueba 0.10 x 3 = 0.30 (PU-02)."),
    "Verificar subtotales, límites y total con precisión decimal.", "T-001, T-003",
    ["PU-01", "PU-02", "PU-03", "PU-04", "PU-05", "PU-06", "PU-07", "SE-04"])
ila("ILA-0018", "Prevención de pedidos duplicados", "EDU-0005", "RF-21", "ACT-0002", "AUT-0001", "FUE-0001",
    "IGU-04-BT-01", "IGU-04", ["pedidos"], ["IGU-04 generó una clave de operación."],
    ["El mesero confirma el pedido (IGU-04-BT-01), quizá más de una vez.", "El sistema busca un pedido con la misma clave de operación.",
     "Si existe, el sistema devuelve ese pedido y no crea otro.", "Si no existe, continúa el registro (ILA-0015)."],
    ["Una misma confirmación produce como máximo un pedido."], "IGU-04-BT-01", "Importante", "Completado", "La clave es un identificador aleatorio por formulario.",
    """
INICIO
  strClave := GET_HIDDEN(IGU-04, "clave")
  IF NOT VACIO(strClave) THEN
      previo := db.QueryOne("SELECT * FROM pedidos WHERE clave_operacion = ?", strClave)
      IF previo != NULO THEN RETORNAR previo END IF      // no se crea otro
  END IF
  CONTINUAR_REGISTRO()                                    // ILA-0015
FIN""",
    ("Doble clic o reenvío del formulario duplica la comanda.", "M", 3, 60, "Resuelto", "Clave de operación (PU-32)."),
    ("Dos envíos simultáneos con la misma clave pasan la consulta previa.", "B", 3, 60, "En proceso", "Restricción única en la base y control del error."),
    "Verificar que repetir la clave no cree un segundo pedido.", "T-001", ["PU-32"])
ila("ILA-0019", "Consulta de pedidos por estado y mesa", "EDU-0005", "RF-11", "ACT-0001, ACT-0002, ACT-0003, ACT-0004", "AUT-0001", "FUE-0001, FUE-0003",
    "IGU-14-BT-01", "IGU-14", ["pedidos", "detalles_pedido"], [],
    ["El usuario indica estado (IGU-14-IP-01) y/o mesa (IGU-14-IP-02) y selecciona Buscar (IGU-14-BT-01).",
     "El sistema devuelve los pedidos que cumplen los filtros.", "Si se pide un pedido inexistente, el sistema muestra TST-031."],
    ["Se obtienen los pedidos filtrados.", "No se modifica ningún registro."], "IGU-14-IP-01, IGU-14-IP-02, IGU-14-BT-01, IGU-14-TB-01", "Vital", "Completado",
    "En la v1.0.0 la búsqueda está disponible por API (GET /api/pedidos?estado=&mesaId=); las pantallas IGU-03, 05 y 06 listan por estado. IGU-14 es un wireframe propuesto.",
    """
INICIO
  enmEstado := PARAMETRO("estado")        // opcional
  idMesa    := PARAMETRO("mesaId")        // opcional
  lst := db.Query("SELECT * FROM pedidos WHERE (? IS NULL OR estado = ?) AND (? IS NULL OR mesa_id = ?)",
                  enmEstado, enmEstado, idMesa, idMesa)
  RESPONDER(200, lst)
  // consulta por identificador
  IF PARAMETRO("id") != NULO AND NOT db.Exists("SELECT 1 FROM pedidos WHERE id = ?", id) THEN
      SHOW_TOAST("TST-031")               // HTTP 404
  END IF
FIN""",
    ("El personal no puede buscar pedidos anteriores desde la pantalla.", "MA", 2, 50, "En proceso", "Implementar IGU-14."),
    ("La consulta devuelve pedidos que no cumplen el filtro.", "B", 3, 50, "En proceso", "Probar el filtro contra la base real; PU-36 usa dobles."),
    "Verificar la consulta con filtros y el error por pedido inexistente.", "T-001", ["PU-35", "PU-36"])
ila("ILA-0020", "Anulación de pedido pendiente", "EDU-0005", "RF-25", "ACT-0002", "AUT-0001", "FUE-0003, FUE-0004",
    "IGU-03-BT-03", "IGU-03", ["pedidos", "mesas", "historial_estados", "eventos_auditoria"], ["El pedido está en estado Pendiente."],
    ["El mesero selecciona Anular pedido (IGU-03-BT-03).", "Si el pedido no existe, el sistema muestra TST-031.",
     "Si el pedido está cerrado o anulado, muestra TST-032; si ya está en preparación o posterior, TST-034.",
     "Si el rol no es Mesero, muestra TST-036.", "El sistema marca el pedido como Anulado (eliminación lógica) y libera la mesa.",
     "El sistema registra historial y auditoría.", "El sistema muestra TST-030."],
    ["El pedido queda Anulado, la mesa Libre y cocina ya no lo ve."], "IGU-03-BT-03, IGU-03-TB-01, IGU-05-TB-01", "Vital", "Completado",
    "Incorporado por la solicitud de cambio CC-01; los cuatro usuarios representados lo puntuaron entre 4 y 5.",
    """
INICIO
  idPedido := ID_DE_FILA(IGU-03-TB-01)
  CLICK_BUTTON(IGU-03-BT-03)
  CAMBIAR_ESTADO(idPedido, "ANULADO", usuario)            // reglas en ILA-0024
  // dentro de la misma transaccion:
  db.Execute("UPDATE mesas SET estado = 'LIBRE' WHERE id = ?", pedido.mesa_id)
  SHOW_TOAST("TST-030")
FIN""",
    ("Anular un pedido que cocina ya empezó desperdicia insumos.", "MB", 4, 60, "Resuelto", "Solo se permite desde Pendiente (PU-60, PU-64)."),
    ("Anulaciones sin responsable favorecen irregularidades.", "MB", 4, 150, "Resuelto", "Historial y auditoría de cada anulación."),
    "Verificar la anulación permitida, los estados y roles rechazados y la liberación de la mesa.", "T-001, T-003",
    ["PU-59", "PU-60", "PU-61", "PU-62", "PU-63", "PU-64", "SE-12"])


# ---- EDU-0006 (tres transiciones con la misma estructura)
def transicion(cod, nombre, rf, actor, boton, igu, desde, hasta, etiqueta, toast, fuentes, coment, r_ila, r_esp, prueba, pruebas):
    ila(cod, nombre, "EDU-0006", rf, actor, "AUT-0002", fuentes, boton, igu,
        ["pedidos", "historial_estados", "eventos_auditoria"], [f"El pedido está en estado {desde}."],
        [f"El usuario selecciona {etiqueta} ({boton}).", "Si el pedido no existe, el sistema muestra TST-031.",
         "El sistema valida la transición y el rol (ILA-0024).", f"El sistema cambia el estado de {desde} a {hasta}.",
         "El sistema registra el historial (ILA-0025) y el evento PEDIDO_ESTADO.", f"El sistema muestra {toast}."],
        [f"El pedido queda en estado {hasta} y el cambio es visible para las demás pantallas al recargar."],
        f"{boton}, {igu}-TB-01", "Vital", "Completado", coment,
        f"""
INICIO
  idPedido := ID_DE_FILA({igu}-TB-01)
  CLICK_BUTTON({boton})
  pedido := db.FindById("pedidos", idPedido)
  IF pedido = NULO THEN
      SHOW_TOAST("TST-031")
  ELSE
      destino := "{hasta.upper().replace(' ', '_').replace('Ó', 'O')}"
      VALIDAR_TRANSICION(pedido.estado, destino, sesion.rol)      // ILA-0024
      INICIAR_TRANSACCION
        db.Execute("UPDATE pedidos SET estado = ? WHERE id = ? AND version = ?", destino, idPedido, pedido.version)
        db.Insert("historial_estados", idPedido, pedido.estado, destino, sesion.usuario, AHORA())
        db.Insert("eventos_auditoria", sesion.usuario, "PEDIDO_ESTADO", "Pedido", idPedido, pedido.estado + "->" + destino)
      CONFIRMAR_TRANSACCION
      SHOW_TOAST("{toast}")
  END IF
FIN""", r_ila, r_esp, prueba, "T-001, T-003", pruebas)


transicion("ILA-0021", "Inicio de preparación", "RF-12", "ACT-0003", "IGU-05-BT-01", "IGU-05", "Pendiente", "En preparación", "Iniciar preparación", "TST-028", "FUE-0004",
           "Cocina ve los pedidos por orden de llegada. Proceso P02.",
           ("Cocina prepara en orden distinto al de llegada sin verlo.", "M", 2, 40, "Resuelto", "La bandeja lista por fecha de creación."),
           ("Dos cocineros inician el mismo pedido.", "MB", 3, 40, "Resuelto", "La segunda transición se rechaza; existe control de versión."),
           "Verificar el inicio válido con historial y auditoría.", ["PU-09", "PU-33", "SE-07"])
transicion("ILA-0022", "Finalización de preparación", "RF-13", "ACT-0003", "IGU-05-BT-02", "IGU-05", "En preparación", "Listo", "Marcar listo", "TST-028", "FUE-0004",
           "El aviso automático a sala queda como requisito candidato.",
           ("El mesero no se entera de que el plato está listo.", "MA", 3, 60, "En proceso", "Aviso en tiempo real en la pantalla del mesero."),
           ("Marcar listo un pedido que no se empezó.", "B", 3, 40, "Resuelto", "Orden estricto de estados."),
           "Verificar la transición a Listo.", ["PU-09", "SE-07"])
transicion("ILA-0023", "Confirmación de entrega", "RF-14", "ACT-0002", "IGU-03-BT-02", "IGU-03", "Listo", "Entregado", "Confirmar entrega", "TST-029", "FUE-0003",
           "",
           ("El mesero olvida confirmar y caja no puede cobrar.", "M", 3, 60, "Resuelto", "El pedido permanece visible como Listo en IGU-03."),
           ("Entregar un pedido pendiente o en preparación.", "B", 4, 60, "Resuelto", "Rechazo verificado (PU-10, PU-14)."),
           "Verificar la entrega válida y el rechazo desde otros estados o roles.", ["PU-09", "PU-10", "PU-14", "SE-07"])
ila("ILA-0024", "Validación de transiciones de estado", "EDU-0006", "RF-15", "ACT-0002, ACT-0003", "AUT-0002", "FUE-0001",
    None, "IGU-05", ["pedidos"], ["Se solicitó un cambio de estado."],
    ["El sistema recibe el estado actual, el destino y el rol.", "Si el pedido está Cerrado o Anulado, muestra TST-032.",
     "Si se pide Cerrado por esta vía, muestra TST-033.", "Si se pide anular un pedido que no está Pendiente, muestra TST-034.",
     "Si el destino no es el siguiente estado del flujo, muestra TST-035.", "Si el rol no corresponde al destino, muestra TST-036.",
     "Si todo es válido, permite el cambio."],
    ["Una transición inválida deja el pedido sin cambios y sin historial."], "IGU-05-TB-01, IGU-03-TB-01", "Vital", "Completado",
    "Flujo: Pendiente > En preparación > Listo > Entregado > Cerrado; Pendiente > Anulado. La API responde 409 o 403.",
    """
FUNCION VALIDAR_TRANSICION(actual, destino, rol)
  IF actual EN ("CERRADO", "ANULADO") THEN ABORTAR("TST-032") END IF
  IF destino = "CERRADO" THEN ABORTAR("TST-033") END IF            // solo el cobro cierra
  IF destino = "ANULADO" THEN
      IF actual != "PENDIENTE" THEN ABORTAR("TST-034") END IF
  ELSE IF SIGUIENTE(actual) != destino THEN
      ABORTAR("TST-035")
  END IF
  IF ROL_RESPONSABLE(destino) != rol THEN ABORTAR("TST-036") END IF
  // EN_PREPARACION, LISTO -> COCINA ; ENTREGADO, ANULADO -> MESERO
FIN FUNCION""",
    ("Un pedido salta etapas y se cobra sin haberse preparado.", "B", 4, 100, "Resuelto", "Máquina de estados única en el dominio."),
    ("Reglas duplicadas en pantalla y servidor se contradicen.", "B", 3, 80, "Resuelto", "La regla vive en una sola clase, cubierta por pruebas."),
    "Verificar saltos, retrocesos, repeticiones, estados finales y roles no autorizados.", "T-001",
    ["PU-10", "PU-11", "PU-12", "PU-13", "PU-14", "PU-15", "PU-16", "PU-17", "PU-34"])
ila("ILA-0025", "Historial de cambios de estado", "EDU-0006", "RF-19", "ACT-0001", "AUT-0002", "FUE-0002, FUE-0003",
    "IGU-14-BT-02", "IGU-14", ["historial_estados"], ["El pedido existe."],
    ["En cada cambio, el sistema guarda pedido, estado anterior, estado nuevo, usuario y fecha.",
     "El usuario solicita el historial de un pedido (IGU-14-BT-02).", "El sistema devuelve los cambios en orden cronológico (IGU-14-TB-02)."],
    ["El historial permite reconstruir los estados del pedido.", "No existe operación para modificarlo."], "IGU-14-BT-02, IGU-14-TB-02", "Importante", "Completado",
    "En la v1.0.0 se consulta por API (GET /api/pedidos/{id}/historial). IGU-14 es un wireframe propuesto.",
    """
INICIO
  lst := db.Query("SELECT * FROM historial_estados WHERE pedido_id = ? ORDER BY id", idPedido)
  RESPONDER(200, lst)
FIN""",
    ("El historial solo es consultable por API.", "MA", 2, 50, "En proceso", "Implementar IGU-14."),
    ("Un cambio de estado queda sin registrar.", "B", 4, 100, "Resuelto", "Se guarda en la misma transacción (PU-33)."),
    "Verificar que cada cambio válido genere historial.", "T-001", ["PU-33", "PU-36"])

# ---- EDU-0007
ila("ILA-0026", "Registro del cobro", "EDU-0007", "RF-16", "ACT-0004", "AUT-0003", "FUE-0001, FUE-0005",
    "IGU-06-BT-01", "IGU-06", ["pedidos", "pagos", "eventos_auditoria"], ["El pedido está en estado Entregado."],
    ["El sistema muestra IGU-06 con los pedidos entregados y su total (IGU-06-LB-01).", "El cajero ingresa el monto recibido (IGU-06-IP-01).",
     "El cajero selecciona Cobrar y cerrar (IGU-06-BT-01).", "Si el monto no es un número, el sistema muestra TST-039.",
     "Si el rol no es Cajero, muestra TST-040; si el pedido no existe, TST-041.",
     "Si ya fue cobrado, muestra TST-042; si no está entregado, TST-043.", "Si el monto es cero o menor, muestra TST-044; si no alcanza, TST-045.",
     "El sistema calcula el cambio y guarda el pago.", "El sistema continúa con el cierre (ILA-0027) y muestra TST-037 y TST-038."],
    ["Existe exactamente un pago para el pedido, con monto, total, cambio, cajero y fecha."], "IGU-06-LB-01, IGU-06-IP-01, IGU-06-BT-01, IGU-06-LB-02", "Vital", "Completado",
    "Solo efectivo; sin propinas ni pagos parciales. Proceso P03.",
    """
INICIO
  strMonto := REEMPLAZAR(TRIM(GET_TEXT(IGU-06-IP-01)), ",", ".")
  CLICK_BUTTON(IGU-06-BT-01)
  IF NOT ES_DECIMAL(strMonto) THEN
      SHOW_TOAST("TST-039")
  ELSE IF cajero.rol != "CAJERO" THEN
      SHOW_TOAST("TST-040")
  ELSE
      INICIAR_TRANSACCION
        pedido := db.FindById("pedidos", idPedido)
        IF pedido = NULO THEN ABORTAR("TST-041") END IF
        IF pedido.estado = "CERRADO" THEN ABORTAR("TST-042") END IF
        IF pedido.estado != "ENTREGADO" THEN ABORTAR("TST-043") END IF
        IF DECIMAL(strMonto) <= 0 THEN ABORTAR("TST-044") END IF
        IF DECIMAL(strMonto) < pedido.total THEN ABORTAR("TST-045") END IF
        decCambio := REDONDEAR(DECIMAL(strMonto) - pedido.total, 2)
        db.Insert("pagos", pedido.id, cajero.id, DECIMAL(strMonto), pedido.total, decCambio, AHORA())
        CERRAR_PEDIDO(pedido)                                   // ILA-0027
        db.Insert("eventos_auditoria", cajero.username, "PAGO_REGISTRADO", "Pedido", pedido.id, "OK monto=" + strMonto)
      CONFIRMAR_TRANSACCION
      SHOW_TOAST("TST-037")
      SHOW_TOAST("TST-038")
  END IF
FIN""",
    ("Se acepta un pago menor que el total.", "B", 5, 100, "Resuelto", "Validación de monto (PU-24, SE-08)."),
    ("Dos cobros simultáneos del mismo pedido.", "MB", 5, 200, "En proceso", "Existe control de versión; falta una prueba concurrente del cobro."),
    "Verificar cobro válido, monto insuficiente o inválido, estado y rol.", "T-001, T-003",
    ["PU-08", "PU-23", "PU-24", "PU-25", "PU-26", "PU-37", "PU-38", "PU-39", "PU-40", "SE-08"])
ila("ILA-0027", "Cierre del pedido y liberación de la mesa", "EDU-0007", "RF-17", "ACT-0004", "AUT-0003", "FUE-0001",
    "IGU-06-BT-01", "IGU-06", ["pedidos", "mesas", "historial_estados"], ["El pago fue validado (ILA-0026)."],
    ["El sistema cambia el pedido a Cerrado.", "El sistema marca la mesa como Libre.", "El sistema registra el historial Entregado > Cerrado.",
     "Todo ocurre en la misma transacción del pago.", "El pedido desaparece de IGU-06-TB-01 y la mesa vuelve a estar disponible en IGU-03."],
    ["Pedido Cerrado y mesa Libre."], "IGU-06-TB-01, IGU-03-LB-01", "Vital", "Completado", "",
    """
FUNCION CERRAR_PEDIDO(pedido)
  db.Execute("UPDATE pedidos SET estado = 'CERRADO' WHERE id = ?", pedido.id)
  db.Execute("UPDATE mesas SET estado = 'LIBRE' WHERE id = ?", pedido.mesa_id)
  db.Insert("historial_estados", pedido.id, "ENTREGADO", "CERRADO", cajero.username, AHORA())
FIN FUNCION""",
    ("La mesa queda ocupada después de cobrar.", "B", 4, 80, "Resuelto", "Misma transacción que el pago (PU-37)."),
    ("Se cierra el pedido sin que el pago quede guardado.", "B", 5, 200, "En proceso", "Transacción única; falta prueba con fallo inducido."),
    "Verificar el cierre y la liberación de la mesa tras el cobro.", "T-001, T-003", ["PU-15", "PU-37", "SE-08"])

# ---- EDU-0008
ila("ILA-0028", "Reporte de ventas por fechas", "EDU-0008", "RF-18", "ACT-0001", "AUT-0004", "FUE-0002, FUE-0005",
    "IGU-02-BT-01", "IGU-09", ["pagos", "eventos_auditoria"], [],
    ["El sistema muestra IGU-09 con la fecha actual por defecto.", "El administrador ingresa desde (IGU-09-IP-01) y hasta (IGU-09-IP-02) y selecciona Consultar (IGU-09-BT-01).",
     "Si falta una fecha, el sistema muestra TST-046; si desde es posterior a hasta, TST-047.", "El sistema suma los pagos del intervalo, incluyendo todo el día final.",
     "El sistema muestra la cantidad (IGU-09-LB-01) y el total (IGU-09-LB-02)."],
    ["Se muestran las ventas cerradas del intervalo.", "No se modifica ningún registro."], "IGU-09-IP-01, IGU-09-IP-02, IGU-09-BT-01, IGU-09-LB-01, IGU-09-LB-02", "Vital", "Completado", "",
    """
INICIO
  datDesde := GET_DATE(IGU-09-IP-01, defecto := HOY())
  datHasta := GET_DATE(IGU-09-IP-02, defecto := HOY())
  CLICK_BUTTON(IGU-09-BT-01)
  IF datDesde = NULO OR datHasta = NULO THEN
      SHOW_TOAST("TST-046")
  ELSE IF datDesde > datHasta THEN
      SHOW_TOAST("TST-047")
  ELSE
      lst := db.Query("SELECT * FROM pagos WHERE fecha BETWEEN ? AND ? ORDER BY fecha",
                      INICIO_DIA(datDesde), INICIO_DIA(datHasta + 1))
      SET_TEXT(IGU-09-LB-01, CONTAR(lst))
      SET_TEXT(IGU-09-LB-02, "S/ " + SUMA(lst.total))
  END IF
FIN""",
    ("El reporte no separa por forma de pago ni producto.", "M", 2, 60, "En proceso", "Requisitos candidatos para otra versión."),
    ("El intervalo excluye ventas del último día.", "B", 4, 100, "Resuelto", "Se consulta hasta el inicio del día siguiente."),
    "Verificar suma, intervalo vacío y fechas inválidas.", "T-001, T-003", ["PU-41", "PU-42", "PU-43", "SE-10"])
ila("ILA-0029", "Exportación del reporte a CSV", "EDU-0008", "RF-22", "ACT-0001", "AUT-0004", "FUE-0002",
    "IGU-09-BT-02", "IGU-09", ["pagos"], ["Hay un intervalo de fechas seleccionado."],
    ["El administrador selecciona Exportar CSV (IGU-09-BT-02).", "El sistema obtiene los pagos del mismo intervalo.",
     "El sistema genera el archivo con las columnas pago_id, pedido_id, fecha, total y cajero, más una fila TOTAL.", "El navegador descarga el archivo ventas_{desde}_{hasta}.csv."],
    ["El archivo contiene los mismos registros y totales del filtro."], "IGU-09-BT-02", "Importante", "Completado",
    "Prioridad baja según el administrador representado.",
    """
INICIO
  CLICK_BUTTON(IGU-09-BT-02)
  r := REPORTE_VENTAS(datDesde, datHasta)                 // ILA-0028
  csv := "pago_id,pedido_id,fecha,total,cajero"
  PARA CADA p EN r.pagos HACER
      csv.AGREGAR_LINEA(p.id, p.pedido_id, p.fecha, p.total, p.cajero.username)
  FIN PARA
  csv.AGREGAR_LINEA("TOTAL", r.cantidad, "", r.total, "")
  DESCARGAR(csv, "ventas_" + datDesde + "_" + datHasta + ".csv")
FIN""",
    ("El archivo con ventas se comparte sin control.", "MB", 3, 100, "En proceso", "Definir quién custodia las exportaciones."),
    ("El archivo no coincide con lo mostrado en pantalla.", "B", 3, 60, "Resuelto", "Usa el mismo servicio del reporte (SE-10)."),
    "Verificar la descarga y su contenido.", "T-003", ["SE-10"])
ila("ILA-0030", "Consulta de auditoría", "EDU-0008", "RF-24", "ACT-0001", "AUT-0004", "FUE-0002",
    "IGU-02-BT-01", "IGU-09", ["eventos_auditoria"], [],
    ["El administrador abre Reportes y auditoría.", "El sistema obtiene los últimos 50 eventos, del más reciente al más antiguo.",
     "El sistema muestra en IGU-09-TB-01 fecha, usuario, acción, entidad y resultado."],
    ["Los eventos se consultan sin posibilidad de modificarlos."], "IGU-09-TB-01", "Importante", "Completado", "No se registran los intentos de acceso fallidos.",
    """
INICIO
  lst := db.Query("SELECT * FROM eventos_auditoria ORDER BY id DESC LIMIT 50")
  PARA CADA e EN lst HACER
      AGREGAR_FILA(IGU-09-TB-01, e.fecha, e.usuario, e.accion, e.entidad, e.entidad_id, e.resultado)
  FIN PARA
FIN""",
    ("Los eventos antiguos no se pueden revisar desde la pantalla.", "M", 2, 50, "En proceso", "Añadir filtros y paginación."),
    ("Alteración directa de la tabla de auditoría en la base.", "B", 4, 200, "En proceso", "Restringir permisos de la base y respaldar."),
    "Verificar el registro y la consulta de eventos.", "T-001, T-003", ["PU-52", "SE-10"])

# ---------------------------------------------------------------- Requisitos no funcionales (en el orden RNF-01..16 del ERS)
# (nombre, atributo, autor, fuente, descripcion, importancia, estado, comentario, riesgo)
N = [
    ("Rendimiento bajo carga", "Eficiencia de desempeño", "AUT-0001", "FUE-0001", "Con 10 usuarios concurrentes durante 5 minutos y rampa de 30 s, el percentil 95 de las transacciones críticas debe ser de 2 s o menos y los errores de 1 % o menos.", "Vital", "Completado", "Medido con JMeter en una sola máquina y base H2.", ("Lentitud en hora punta.", "MB", 4, 200, "Resuelto", "Escenarios de carga y estrés repetibles.")),
    ("Seguridad de acceso", "Seguridad", "AUT-0001", "FUE-0001", "El 100 % de las solicitudes a rutas restringidas sin permiso debe ser rechazado por el servidor.", "Vital", "Completado", "SeguridadApiIT y SE-03.", ("Acceso no autorizado a caja o administración.", "MB", 5, 300, "Resuelto", "Reglas por rol en el servidor.")),
    ("Persistencia de datos", "Fiabilidad", "AUT-0001", "FUE-0001", "El 100 % de los pedidos y pagos confirmados debe conservarse tras reiniciar la aplicación.", "Vital", "Completado", "Prueba RP-01.", ("Pérdida de ventas al reiniciar.", "B", 5, 500, "Resuelto", "Base en archivo y prueba de reinicio.")),
    ("Facilidad de uso", "Usabilidad", "AUT-0002", "FUE-0002", "Al menos 4 de 5 usuarios representativos deben registrar un pedido de tres productos en 2 minutos o menos, sin ayuda.", "Importante", "Pendiente", "Requiere participantes. El administrador representado estima aceptable cerca de 1 minuto (sin medición).", ("El personal rechaza el sistema por lento de usar.", "M", 4, 300, "En proceso", "Ejecutar la prueba de usabilidad.")),
    ("Cobertura de pruebas", "Mantenibilidad", "AUT-0002", "FUE-0001", "Al menos el 80 % de las líneas de los paquetes de lógica de negocio debe estar cubierto por pruebas unitarias.", "Vital", "Completado", "JaCoCo: regla comprobada en mvn verify.", ("Cambios que rompen reglas sin detectarse.", "B", 4, 200, "Resuelto", "Compilación falla bajo el umbral.")),
    ("Integridad transaccional", "Fiabilidad", "AUT-0002", "FUE-0001", "Ante fallos antes de confirmar, no deben quedar pedidos, pagos o cierres parciales.", "Vital", "Pendiente", "Cubierto con dobles de prueba; falta la prueba de integración con fallo inducido.", ("Datos parciales tras un error.", "MB", 5, 300, "En proceso", "Prueba con fallo inducido.")),
    ("Disponibilidad local", "Fiabilidad", "AUT-0002", "FUE-0001", "Durante 60 minutos sin fallos inducidos, el sistema debe responder al 99 % o más de las verificaciones periódicas.", "Importante", "Pendiente", "Solo se midieron 15 minutos.", ("Caída durante el servicio.", "MB", 4, 400, "En proceso", "Completar el escenario de 60 minutos.")),
    ("Compatibilidad entre navegadores", "Compatibilidad", "AUT-0003", "FUE-0001", "Los flujos de aceptación deben ejecutarse en dos navegadores modernos.", "Importante", "Completado", "Chrome y Edge, ambos de motor Chromium.", ("Fallos en un navegador distinto.", "MB", 3, 100, "En proceso", "Probar un navegador de otro motor.")),
    ("Precisión monetaria", "Adecuación funcional", "AUT-0003", "FUE-0005", "El 100 % de los importes de dos decimales debe coincidir con el resultado decimal esperado.", "Vital", "Completado", "BigDecimal.", ("Descuadres de caja.", "B", 5, 100, "Resuelto", "Pruebas PU-01 a PU-08.")),
    ("Control de concurrencia", "Fiabilidad", "AUT-0003", "FUE-0003", "En 20 intentos concurrentes sobre una misma mesa nunca deben confirmarse dos pedidos abiertos.", "Vital", "Completado", "Prueba CO-01.", ("Pedidos duplicados por mesa.", "B", 4, 80, "Resuelto", "Bloqueo de fila.")),
    ("Recuperación de datos", "Fiabilidad", "AUT-0003", "FUE-0001", "Un respaldo restaurado debe recuperar el 100 % de los registros del conjunto de validación.", "Importante", "Completado", "Prueba RP-02.", ("Respaldo que no se puede restaurar.", "MB", 5, 500, "En proceso", "Programar respaldos y ensayarlos.")),
    ("Trazabilidad", "Mantenibilidad", "AUT-0004", "FUE-0001", "El 100 % de los requisitos de la línea base debe tener al menos una prueba y evidencia con versión.", "Importante", "Completado", "Matriz de trazabilidad.", ("Requisitos sin verificar.", "MB", 3, 100, "Resuelto", "Matriz actualizada con cada versión.")),
    ("Observabilidad", "Seguridad (responsabilidad)", "AUT-0004", "FUE-0002", "El 100 % de las operaciones críticas debe generar un evento con identificador, fecha, actor y resultado.", "Importante", "Pendiente", "Verificación parcial: no todas las operaciones se comprueban y no se auditan accesos fallidos.", ("Acciones sin responsable.", "M", 3, 150, "En proceso", "Completar eventos y sus pruebas.")),
    ("Protección de credenciales", "Seguridad", "AUT-0004", "FUE-0001", "Ninguna contraseña debe almacenarse en texto plano ni aparecer en los registros del sistema.", "Vital", "Completado", "Prueba SG-06.", ("Filtración de contraseñas.", "B", 5, 400, "Resuelto", "Hash BCrypt.")),
    ("Construcción reproducible", "Portabilidad", "AUT-0004", "FUE-0001", "El proyecto debe compilar y ejecutar sus pruebas desde una instalación limpia con comandos documentados.", "Importante", "Completado", "Comprobado clonando el repositorio.", ("El sistema solo funciona en un equipo.", "B", 3, 150, "Resuelto", "README y construcción con Maven.")),
    ("Control de errores", "Fiabilidad (tolerancia a fallos)", "AUT-0004", "FUE-0001", "El 100 % de las entradas inválidas del catálogo de pruebas debe recibir una respuesta controlada sin traza interna.", "Vital", "Completado", "Pruebas SG-05 y SE-05.", ("Se expone información interna al usuario.", "B", 4, 150, "Resuelto", "Respuestas sin traza.")),
]

TIPOS_PRUEBA = [("T-001", "Unitaria (JUnit 5 y Mockito)", "PU"), ("T-002", "Concurrencia (integración)", "CO"),
                ("T-003", "Aceptación en navegador (Selenium)", "SE"), ("T-004", "Seguridad (integración)", "SG")]
