"""Fichas de herramientas (nombre, version exacta, finalidad, instalacion, procedencia, licencia, configuracion, procedimiento, archivos)."""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "tools"))
import docgen as g  # noqa: E402

d = g.nuevo("Fichas de herramientas y entorno de trabajo", "Seccion 4 del informe - Herramientas y configuracion", "v1.0.0", "G00")
g.p(d, "Cada ficha registra la version EXACTA usada en las evidencias. Las versiones se obtuvieron del entorno real (Maven, repositorio local .m2, ejecutables). "
       "Las herramientas de referencia del enunciado que NO se pudieron usar se declaran con su impedimento y la sustitucion propuesta (requiere validacion docente).")
g.h(d, "1. Entorno")
g.tabla(d, ["Elemento", "Valor"], [
    ["Sistema operativo", "Windows 11 Pro 10.0.26200"],
    ["Equipo", "Intel Core i7-12700KF (12 nucleos fisicos / 20 logicos), 15.8 GB RAM"],
    ["IDE / editor", "Visual Studio Code con extension de asistente de IA (ver declaracion de IA)"],
    ["Repositorio", "Apache Subversion 1.14.5 (svnserve en localhost:3690); la copia de trabajo en carpeta 'wc'"],
], [4, 12])

g.h(d, "2. Fichas")
fichas = [
    ("JDK (Oracle Java SE)", "17.0.12 LTS", "Compilar y ejecutar el producto y las pruebas", "Instalador del proveedor; JAVA_HOME en el PATH", "oracle.com/java", "Oracle No-Fee Terms and Conditions",
     "Ninguna adicional", "java -version", "-"),
    ("Apache Maven", "3.9.9", "Construccion, dependencias, ejecucion de pruebas e informes", "ZIP binario descomprimido en tools/ (sin instalacion)", "archive.apache.org/dist/maven", "Apache License 2.0",
     "pom.xml (Spring Boot parent 3.3.5)", "mvn test | mvn verify | mvn spring-boot:run", "target/ (clases, reportes, jar)"),
    ("Spring Boot (Web, Security, Data JPA, Thymeleaf, Validation, Actuator)", "3.3.5", "Framework del producto", "Dependencia Maven", "start.spring.io / Maven Central", "Apache License 2.0",
     "application.properties; perfiles carga y postgres", "mvn spring-boot:run", "target/restaurante-pedidos-1.0.0.jar"),
    ("H2 Database", "2.2.224", "Base de datos embebida en archivo (demo y pruebas)", "Dependencia Maven (runtime)", "Maven Central", "MPL 2.0 / EPL 1.0", "spring.datasource.url=jdbc:h2:file:./data/restaurante", "Automatica", "data/restaurante.mv.db"),
    ("PostgreSQL JDBC driver", "42.7.4", "Perfil de produccion (el SERVIDOR PostgreSQL NO se instalo)", "Dependencia Maven (runtime)", "Maven Central", "BSD-2-Clause",
     "application-postgres.properties", "-Dspring-boot.run.profiles=postgres", "LIMITACION: perfil escrito pero no probado contra un servidor PostgreSQL"),
    ("JUnit Jupiter (JUnit 5)", "5.10.5", "Pruebas unitarias", "Dependencia Maven (spring-boot-starter-test)", "Maven Central", "Eclipse Public License 2.0",
     "Solo API Jupiter (org.junit.jupiter); sin mezclar JUnit 4", "mvn test", "target/surefire-reports/*.xml"),
    ("Mockito", "5.11.0", "Dobles de prueba para aislar servicios de repositorios", "Dependencia Maven (spring-boot-starter-test)", "Maven Central", "MIT", "MockitoExtension, estrictez LENIENT donde se declara", "mvn test", "-"),
    ("Maven Surefire Plugin", "3.2.5", "Ejecutor de pruebas y reportes XML", "Plugin Maven (gestionado por Spring Boot)", "Maven Central", "Apache License 2.0", "Por defecto: *Test; *IT con -Dtest", "mvn test", "target/surefire-reports"),
    ("JaCoCo", "0.8.12", "Cobertura de lineas (meta >= 80 % en domain y service)", "Plugin Maven", "Maven Central", "Eclipse Public License 2.0",
     "pom.xml: prepare-agent, report, check (incluye domain/** y service/**; excluye model, repository, web y config)", "mvn verify", "target/site/jacoco/index.html, jacoco.csv, jacoco.exec"),
    ("Selenium WebDriver (selenium-java)", "4.25.0", "Pruebas de aceptacion y regresion web", "Dependencia Maven (test)", "Maven Central", "Apache License 2.0",
     "ChromeOptions headless; esperas explicitas; capturas ante fallo", 'mvn test -Dtest="*IT"', "target/capturas-selenium, surefire-reports"),
    ("Google Chrome", "158.0.8127.37", "Navegador de las pruebas Selenium", "Instalado previamente", "google.com/chrome", "Freeware (Google ToS)", "Gestor de contrasenas desactivado en el perfil de pruebas", "-", "-"),
    ("ChromeDriver (via Selenium Manager)", "158.0.8127.88", "Controlador del navegador, descargado automaticamente", "Selenium Manager (incluido en selenium-java)", "googlechromelabs.github.io", "BSD-3-Clause (Chromium)", "Cache en ~/.cache/selenium", "Automatica", "-"),
    ("Apache JMeter", "5.6.3", "Pruebas de rendimiento (carga, estres, pico, estabilidad)", "ZIP binario descomprimido en tools/", "archive.apache.org/dist/jmeter", "Apache License 2.0",
     "Planes .jmx generados por scripts/generar_jmx.py; modo no grafico", "scripts/ejecutar-escenario.ps1", ".jmx, .jtl, reporte HTML, monitoreo.csv"),
    ("Apache Subversion (CLI, build de VisualSVN)", "1.14.5", "Control de configuracion (repositorio, ramas, etiquetas)", "ZIP binario descomprimido en tools/subversion", "visualsvn.com/downloads", "Apache License 2.0",
     "svnserve con authz y passwd por rol", "scripts de G05", "repositorio/, dump y respaldo portable"),
    ("TortoiseSVN", "NO INSTALADO", "Cliente grafico SVN de la guia 5", "Requiere instalador con privilegios de administrador", "tortoisesvn.net", "GPL",
     "IMPEDIMENTO: no se instalo; se uso el cliente de linea de comandos svn.exe (mismas operaciones)", "-", "SUSTITUCION A VALIDAR POR EL DOCENTE"),
    ("PlantUML", "1.2024.7", "Diagramas UML y mockups (fuente editable + PNG)", "JAR ejecutable en tools/", "github.com/plantuml/plantuml", "GPL (distribucion GPL)", "Layout 'smetana' (sin Graphviz)", "java -jar plantuml.jar -tpng", "G03_Analisis/png, png_mockups"),
    ("Python", "3.13.9", "Scripts de generacion de documentos, analisis de resultados y planes JMeter", "Instalado previamente", "python.org", "PSF License", "-", "python <script>.py", "-"),
    ("python-docx / openpyxl / matplotlib", "1.2.0 / 3.1.5 / 3.11.0", "Generar documentos Word, libros Excel con formulas y graficos", "pip install", "PyPI", "MIT / MIT / PSF-based",
     "Fuentes en cada carpeta G0x/generar_*.py", "python generar_*.py", "Los .docx y .xlsx entregados"),
    ("Microsoft Excel / LibreOffice Calc", "NO DISPONIBLE en el entorno de generacion", "Estimacion y riesgos (referencia del enunciado)", "-", "-", "-",
     "Los libros se generan con openpyxl CON FORMULAS vivas; se recalculan al abrirlos en Excel/LibreOffice. Los valores se verificaron con un calculo independiente en Python",
     "-", "SUSTITUCION: el docente puede abrirlos y recalcular"),
    ("PILAR (CCN-CERT)", "NO USADO", "Gestion de riesgos MAGERIT (ruta de referencia)", "Requiere solicitud de licencia al CCN", "pilar.ccn-cert.cni.es", "Licencia restringida (solicitud)",
     "IMPEDIMENTO: no se obtuvo licencia a tiempo; se uso libro Excel con el calculo MAGERIT", "-", "SUSTITUCION A VALIDAR POR EL DOCENTE"),
]
for f in fichas:
    g.h(d, f[0], 3)
    g.tabla(d, ["Campo", "Detalle"], [["Version exacta", f[1]], ["Finalidad", f[2]], ["Requisitos / instalacion", f[3]], ["Procedencia", f[4]], ["Licencia / acceso", f[5]],
                                      ["Configuracion", f[6]], ["Procedimiento de ejecucion", f[7]], ["Archivos generados", f[8]]], [4, 12], tam=8.5)

g.h(d, "3. Comparacion de al menos dos opciones por area (guias 1 a 6)")
g.tabla(d, ["Area / guia", "Opcion elegida", "Alternativa comparada", "Motivo de la eleccion"], [
    ["G01-G02 Requisitos y cambios", "Registro Excel versionado en SVN", "OSMRT / REM; GitHub Issues o Jira", "Sin instalacion; el historial queda en el mismo repositorio SVN. Debilidad: trazas manuales."],
    ["G03 Modelado", "PlantUML (fuente de texto)", "diagrams.net (editor grafico)", "Texto versionable y reproducible en SVN; exporta PNG. Debilidad: layout menos fino."],
    ["G03 Mockups", "PlantUML Salt", "Moqups", "Fuente editable sin cuenta; Moqups requiere cuenta web."],
    ["G04 Estimacion", "Libro Excel con formulas (generado con openpyxl)", "LibreOffice Calc", "El formato .xlsx abre en ambos; formulas verificadas con calculo independiente."],
    ["G05 Configuracion", "Subversion (obligatorio)", "Git + GitHub (comparativo)", "El enunciado exige SVN. Git es distribuido, ramas baratas y PRs en GitHub; SVN es centralizado con permisos por ruta (se uso authz)."],
    ["G06 Riesgos", "Libro Excel con calculo MAGERIT", "PILAR; RiskyProject; Pirani", "PILAR no se obtuvo; Excel reproduce valor x degradacion x frecuencia pero no la propagacion por dependencias."],
    ["G07 Pruebas unitarias", "JUnit 5 + Mockito", "TestNG; JUnit 4", "JUnit 5 es el estandar actual de Spring Boot 3; la guia menciona JUnit 4, TestNG y Cactus (Cactus esta descontinuado)."],
], [3.2, 3.6, 3.8, 5.4], tam=8.5)
g.guardar(d, Path(__file__).parent / "G00_Fichas_de_Herramientas.docx")
