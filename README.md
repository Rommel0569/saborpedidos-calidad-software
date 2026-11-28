# SaborPedidos

Sistema web de gestión de pedidos para restaurantes. Trabajo Final Integrador de **Calidad de Software** (UNSA, Escuela Profesional de Ingeniería de Sistemas), Grupo E.

**Integrantes:** Chambi Velasquez Rommel Abraham · Chura Monroy Daniel Wilston · Martell Villanueva Gabriela Vanessa · Soncco Mamani Max Junior
**Docente:** Ing. José Rafael Delgado Bastidas

![Tablero del mesero](docs/capturas-v2/02_mesero_tablero.png)

> **Versión 2.0:** interfaz en React, API en Spring Boot y PostgreSQL/Supabase. Detalles en [producto/README.md](producto/README.md) y publicación en [DESPLIEGUE.md](DESPLIEGUE.md).
> Los documentos de las carpetas `G00`–`G09`, los manuales y el informe final describen la **versión 1.0.0** (etiqueta SVN, y etiqueta [`v1.0.0`](../../tree/v1.0.0) de este repositorio).

## Ejecutar

Requisitos: JDK 17 y Maven 3.9 o superior.

```bash
cd producto
mvn spring-boot:run      # http://localhost:8080
```

| Usuario | Clave | Rol |
|---|---|---|
| admin | admin123 | Administrador |
| mesero1 | mesero123 | Mesero |
| cocina1 | cocina123 | Cocina |
| cajero1 | cajero123 | Cajero |

Credenciales de demostración: no usar en un sistema real.

## Probar

```bash
mvn verify               # 95 pruebas unitarias y cobertura
mvn test -Dtest="*IT"    # 53 pruebas de integración y aceptación (requiere Google Chrome)
```

## Procesos de negocio

1. **Registro de pedido** (mesero).
2. **Preparación y entrega** (cocina y mesero).
3. **Cobro y cierre** (cajero).

| Cocina | Caja | Reportes |
|---|---|---|
| ![Cocina](docs/capturas-v2/08_cocina_en_preparacion.png) | ![Caja](docs/capturas-v2/10_caja_cobro.png) | ![Reportes](docs/capturas-v2/18_admin_reportes_auditoria.png) |

**Tecnología:** React 18, TypeScript, Vite, Java 17, Spring Boot 3.3.5, Spring Security, Spring Data JPA, Flyway, H2 / PostgreSQL, JUnit 5, Mockito, JaCoCo, Selenium, Apache JMeter, Subversion.

## Contenido

| Carpeta | Contenido |
|---|---|
| `producto/` | Código fuente v2.0.0 (la v1.0.0 está en la etiqueta [`v1.0.0`](../../tree/v1.0.0)) |
| `Diapositivas/` | Presentación del segundo entregable |
| `Informe_Final/` | Informe final, dictamen de liberación, manifiesto y PDF completo |
| `G00_Herramientas/` | Fichas de herramientas |
| `G01_Requerimientos/` | ERS, elicitación, cronograma y catálogo de requisitos (educción, ilación y especificación) |
| `G02_Proceso_Requerimientos/` | Registro de requisitos y solicitudes de cambio |
| `G03_Analisis/` | SDD, UML y mockups |
| `G04_Dimensionamiento/` | NESMA, COSMIC y COCOMO |
| `G05_Configuracion/` | Subversion: informe, evidencias, repositorio (`.zip`) y volcado |
| `G06_Riesgos/` | Análisis MAGERIT |
| `G07_Pruebas_Unitarias/` | Informe, reportes y defecto controlado |
| `G08_Rendimiento/` | Planes JMeter, resultados y análisis |
| `G09_Calidad_Selenium/` | Informe, reportes y capturas |
| `Manuales/` | Manual de usuario y manual técnico |
| `Trazabilidad_y_Defectos/` | Matriz de trazabilidad y registro de defectos |
| `tools/` | Scripts que generan los documentos |

La versión entregada **v1.0.0** corresponde a `trunk@r22` del repositorio Subversion (26 revisiones). Para revisarlo, descomprimir `G05_Configuracion/repositorio_portable.zip` y ejecutar:

```bash
svn log file:///<ruta>/restaurante
svn ls  file:///<ruta>/restaurante/tags
```

Los scripts de generación y ejecución usan rutas absolutas del equipo donde se crearon; para volver a ejecutarlos hay que ajustarlas.

## Limitaciones declaradas

- La elicitación se hizo con usuarios representados; no hay datos de campo.
- Las horas reales de trabajo están pendientes de registro.
- El perfil PostgreSQL no se probó contra un servidor; el rendimiento se midió con H2 y en una sola máquina.
- PILAR y TortoiseSVN se sustituyeron por un libro Excel y el cliente de línea de comandos.

## Asistencia de IA

El código, las pruebas, los scripts y los documentos se elaboraron con asistencia de IA (Claude, Anthropic) bajo la dirección del equipo.
