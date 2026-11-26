"""Informe G05 (gestion de configuracion). Lee el historial SVN real y los archivos de evidencia."""
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "tools"))
import docgen as g  # noqa: E402

AQUI = Path(__file__).parent
EV = AQUI / "evidencias"
SVN = RAIZ / "tools" / "subversion" / "bin" / "svn.exe"
URL = "svn://localhost/restaurante"


def svn(*args):
    r = subprocess.run([str(SVN), "--username", "evaluador", "--password", "clave-evaluador", "--no-auth-cache", "--non-interactive", *args],
                       capture_output=True, text=True, timeout=120)
    return r.stdout


log = svn("log", "--xml", "-v", URL)
entradas = re.findall(r'<logentry\s+revision="(\d+)">\s*<author>(.*?)</author>\s*<date>(.*?)</date>\s*<paths>(.*?)</paths>\s*<msg>(.*?)</msg>', log, re.S)
filas = []
for rev, autor, fecha, paths, msg in entradas:
    filas.append([f"r{rev}", autor, fecha[:19].replace("T", " "), msg.strip().replace("\n", " ")[:170]])
filas.sort(key=lambda x: int(x[0][1:]))


def tail(nombre, n=14, filtro=None):
    f = EV / nombre
    if not f.exists():
        return "[evidencia no encontrada]"
    t = f.read_text(encoding="utf-8", errors="ignore").splitlines()
    if filtro:
        t = [x for x in t if re.search(filtro, x)]
    return "\n".join(t[-n:] if n < 0 else t[:n])


d = g.nuevo("Gestion de configuracion con Subversion", "Guia 5 - Control de elementos y versiones", "v1.0.0", "G05")
g.h(d, "I. Objetivo")
g.p(d, "Controlar los elementos de configuracion de SaborPedidos (requisitos, diseno, codigo, base de datos, scripts, pruebas y documentacion) en un repositorio Apache Subversion, "
       "con estructura trunk/branches/tags, permisos por rol, ramas, resolucion de conflictos, etiqueta v1.0.0 y recuperacion de versiones.")
g.h(d, "II. Procedimiento realizado")
g.lista(d, [
    "Instalacion: Apache Subversion 1.14.5 (binarios portables, build de VisualSVN) en tools/subversion; servidor svnserve en localhost:3690. TortoiseSVN no se instalo (requiere privilegios de administrador): se uso el cliente de linea de comandos svn.exe, que ejecuta las mismas operaciones (add, commit, update, merge, copy, resolve).",
    "Repositorio creado con svnadmin y estructura estandar trunk, branches y tags (r1).",
    "Permisos por ruta (authz) con cuentas por ROL: analista, desarrollador, configurador y evaluador. Solo el configurador escribe en /tags; el evaluador no escribe en src/main.",
    "Importacion del producto ya construido en revisiones por capas (r2-r11) y cambios reales posteriores (mejora de rendimiento, pruebas, rama CC-01, conflicto, etiqueta).",
    "Rama cc-01-anulacion para el cambio CC-01, sincronizacion con trunk con un conflicto real resuelto de forma controlada y reintegracion.",
    "Etiqueta v1.0.0, comprobacion de que coincide con el codigo entregado, recuperacion de una revision anterior y respaldo portable del repositorio.",
])
g.nota(d, "Honestidad sobre el historial: el codigo se escribio antes de existir el repositorio. Las revisiones r2 a r11 lo ordenan por capas para que el historial sea auditable; "
          "las revisiones posteriores corresponden a cambios hechos sobre el repositorio. Las fechas reflejan el dia real de cada commit. "
          "Los autores son roles; la equivalencia con personas se documenta en la ERS (rotacion de roles).", "aviso")

g.h(d, "Elementos de configuracion y politica")
g.tabla(d, ["Elemento (tipo)", "Ubicacion en el repositorio", "Responsable (rol)"], [
    ["Requisitos (ERS, instrumentos, registro de requisitos)", "G01_Requerimientos, G02_Proceso_Requerimientos", "Analista"],
    ["Diseno (SDD, UML, mockups)", "G03_Analisis", "Analista"],
    ["Estimacion", "G04_Dimensionamiento", "Analista"],
    ["Codigo fuente", "producto/src/main", "Desarrollador"],
    ["Base de datos y datos semilla", "producto/src/main/java/.../config/DatosDemo.java; esquema generado por JPA", "Desarrollador"],
    ["Scripts (JMeter, ejecucion, monitoreo, SVN)", "G08_Rendimiento/scripts, G05_Configuracion/scripts", "Evaluador / Configurador"],
    ["Pruebas", "producto/src/test", "Evaluador"],
    ["Documentacion y manuales", "Manuales, informe final", "Todos"],
], [6, 6.5, 3.5], tam=8.5)
g.tabla(d, ["Politica", "Regla"], [
    ["Estructura", "trunk (desarrollo), branches/<tipo>-<id> (cambios), tags/vX.Y.Z (versiones liberadas)"],
    ["Nombres de versiones", "vMAYOR.MENOR.PARCHE (version semantica): v1.0.0 es la entrega final; las ramas de cambio usan el ID de la solicitud (cc-01-anulacion)"],
    ["Mensajes de commit", "rN: que cambio y por que, con IDs de requisito/cambio/defecto (RF-xx, CC-xx, DEF-xx)"],
    ["Permisos", "/tags: solo configurador (rw). /trunk/producto/src/main: desarrollador y configurador. /trunk/producto/src/test: evaluador, desarrollador y configurador. Autenticacion obligatoria (sin acceso anonimo)."],
    ["Integracion", "Sincronizar la rama con trunk (svn merge ^/trunk), resolver conflictos, ejecutar pruebas y reintegrar (svn merge ^/branches/...)."],
], [3.5, 12.5], tam=8.5)

g.h(d, "III. Resultados obtenidos")
g.h(d, "III.1 Historial de revisiones (svn log real)", 2)
g.tabla(d, ["Rev.", "Autor (rol)", "Fecha", "Mensaje"], filas, [1.2, 2.6, 3.1, 9.1], tam=7.5)
g.p(d, f"Total de revisiones: {len(filas)} (minimo exigido: 8 significativas).")
g.h(d, "III.2 Creacion, importacion, checkout, update, cambios y commit", 2)
g.nota(d, tail("01_creacion_repositorio.txt", 26, r"svnadmin|svnserve|Committed|Checked out|Access denied|Authentication error|^\$ s |^\$ svn"), "ok")
g.h(d, "III.3 Verificacion de permisos por rol", 2)
g.p(d, "El evaluador y el desarrollador no pueden crear etiquetas; el evaluador no puede escribir en trunk; una contrasena incorrecta se rechaza (E220004 acceso denegado, E170001 autenticacion).")
g.h(d, "III.4 Rama, conflicto y resolucion controlada", 2)
g.lista(d, [
    "r12: rama cc-01-anulacion creada desde trunk@r11. r17: cambio CC-01 en la rama.",
    "Mientras tanto trunk recibio r13-r16 (pruebas, mejora de rendimiento, mensaje de transicion, DEF-08).",
    "Primera sincronizacion (merge de trunk en la rama): SVN fusiono SIN conflicto porque las ediciones no coincidian en lineas; se descarto (svn revert) para demostrar un conflicto real.",
    "r18 (rama) y r19 (trunk) editaron la MISMA linea del comentario de cabecera de MaquinaEstados con textos distintos.",
    "La sincronizacion produjo 'Text conflicts: 1'. Estado anterior conservado en evidencias/conflicto (version de la rama, version de trunk y archivo con marcas).",
    "Decision: conservar ambas ideas (CC-01/RF-25 y RF-19) en un solo comentario. Resultado: svn resolve --accept working, 73 pruebas unitarias en verde con cobertura cumplida, 12/12 Selenium, commit r20 y reintegracion en trunk (r21).",
])
g.p(d, "Archivo con marcas de conflicto (extracto):", negrita=True)
g.nota(d, tail("05_conflicto_integracion.txt", 12, r"^<<<<<<<|^\|\|\|\|\|\|\||^=======|^>>>>>>>|^ \* RF-12|merge-right|working|Text conflicts"), "aviso")
g.h(d, "III.5 Etiqueta v1.0.0, coincidencia con el codigo entregado y recuperacion", 2)
g.nota(d, tail("06_etiqueta_recuperacion_respaldo.txt", 40, r"Committed|SIN DIFERENCIAS|Access denied|E220004|ANULADO|Exported|^[0-9]$|recuperacion|youngest|verified|Loaded|Replaying|^[0-9]+$"), "ok")
g.h(d, "III.6 Respaldo portable", 2)
g.p(d, "Se genero un volcado del repositorio (svnadmin dump) en G05_Configuracion/respaldo y se comprobo que es restaurable cargandolo en un repositorio nuevo (svnadmin load) con las mismas revisiones y la misma etiqueta. "
       "El repositorio completo tambien se entrega copiado en G05_Configuracion/repositorio.")

g.h(d, "Comparacion: SVN (tecnologia) frente a Git (tecnologia) y GitHub (plataforma)")
g.tabla(d, ["Aspecto", "Subversion", "Git", "GitHub (plataforma)"], [
    ["Modelo", "Centralizado: un servidor con la historia", "Distribuido: cada copia tiene toda la historia", "Aloja repositorios Git; no es una tecnologia de versionado"],
    ["Ramas y etiquetas", "Copias baratas del arbol (svn copy); convencion trunk/branches/tags", "Ramas livianas nativas; etiquetas como referencias", "Ramas, etiquetas y releases sobre Git"],
    ["Permisos", "Por ruta (authz): se uso para proteger /tags y src/main", "Por repositorio/rama (en la plataforma)", "Reglas de proteccion de ramas, revisores"],
    ["Revisiones", "Numero global creciente (r12) facil de citar en evidencias", "Hash de commit", "Hash + numero de PR"],
    ["Trabajo sin conexion", "Limitado", "Completo", "-"],
    ["Revision de codigo", "Externa", "Externa", "Pull requests, issues, CI integrados"],
    ["Uso en este trabajo", "Obligatorio (guia 5)", "Solo comparativo", "Solo comparativo"],
], [2.6, 4.4, 4.4, 4.6], tam=8)
g.h(d, "IV. Analisis de resultados")
g.lista(d, [
    "El conflicto fue real y localizado en una sola linea; resolverlo exigio decidir el contenido final y volver a probar: la regresion detecta un merge mal resuelto.",
    "Citar revisiones (rN) en cada evidencia permite responder que version se probo; el manifiesto de evidencias la asocia a cada reporte.",
    "Los permisos por ruta evitaron que roles no autorizados modificaran la etiqueta o el codigo fuente (evidencia de acceso denegado).",
    "Limitacion: las cuentas por rol no distinguen quien (persona) ejecuto cada commit; se documenta la rotacion de roles. El repositorio vive en una sola maquina: por eso se entrega el respaldo portable.",
])
g.h(d, "V. Conclusiones")
g.lista(d, ["El repositorio permite reconstruir cualquier version: v1.0.0 coincide con trunk y r11 se recupero sin afectar la entrega vigente.",
            "La disciplina de ramas por solicitud de cambio conecto G02 (cambios), G05 (configuracion) y G07/G09 (pruebas repetidas tras el cambio)."])
g.h(d, "Cuestionario (PRAC05)")
g.tabla(d, ["Pregunta", "Respuesta"], [
    ["a) Hasta que nivel de recuperacion de versiones pasadas se puede realizar?", "Hasta la revision 0 del repositorio: SVN conserva TODAS las revisiones (cada commit es atomico e inmutable). Se puede exportar, comparar o copiar cualquier revision (aqui: r11 recuperada y copiada a una rama)."],
    ["b) Cual es la estructura del nombre o etiqueta propuesta para cada version?", "vMAYOR.MENOR.PARCHE bajo /tags (v1.0.0); ramas de cambio como branches/cc-NN-descripcion; mensajes rN con IDs de requisito/cambio/defecto."],
    ["c) Diagrama de actualizacion de version luego de un cambio", "Solicitud de cambio aprobada -> svn copy trunk a branches/cc-NN -> commits en la rama -> svn merge ^/trunk (sincronizar y resolver conflictos) -> pruebas -> svn merge ^/branches/cc-NN en trunk -> commit -> svn copy trunk a tags/vX.Y.Z."],
], [5, 11], tam=9)
g.guardar(d, AQUI / "G05_Informe_Configuracion.docx")
