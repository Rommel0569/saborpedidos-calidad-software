# Pruebas adicionales de SaborPedidos

Cierran los huecos detectados frente a las guias PRAC07, PRAC08 y PRAC09 y al dictamen de liberacion.
**Estas pruebas se escribieron sin poder ejecutarlas** (el entorno de redaccion no tenia Maven ni JMeter): hay que
correrlas en su equipo, revisar fallos y recien entonces documentar resultados.

| Prueba | Archivo | Que cubre | Origen del hueco |
| --- | --- | --- | --- |
| MI-01 a MI-06 | `producto/src/test/.../web/EntradasMaliciosasIT.java` | Inyeccion SQL, scripts, fechas invalidas, usuarios invalidos y cadenas de inyeccion en el ingreso | Seguridad mas alla de roles |
| Rectangle | `junit_anexo1/Rectangle*.java` | Anexo 1 de PRAC07 en JUnit 5, con aserciones que si fallan | Guia PRAC07 |
| Estabilidad 60 min | `jmeter/estabilidad_60min.jmx` | RNF-07: 10 usuarios durante 3600 s | Dictamen: solo se midieron 15 min |
| EJ1, EJ3 a EJ10, EJ27 | `selenium_python/ej*.py` | Ejercicios de PRAC09 aplicados a SaborPedidos (EJ27 usa Edge porque Internet Explorer fue retirado) | Guia PRAC09 |

## Como ejecutar
1. Actualice el repositorio e instale Java 17, Maven, Python 3, Chrome, Edge y JMeter 5.6.3.
2. `cd Pruebas_Adicionales` y ejecute `.\ejecutar_todo.ps1` (el paso 5 dura 60 minutos; puede ejecutarse aparte).
3. Comprima `evidencia_final` y envielo para armar las diapositivas con resultados reales.

## Notas de honestidad
- Si una prueba MI-xx falla, es un hallazgo real del producto: registrelo como defecto, no ajuste la prueba para que pase.
- Los ejercicios Python dependen de los identificadores de la interfaz React (por ejemplo `btn-activo-cocina1`).
  Si un identificador cambio, corrijalo en el ejercicio.
- La clase `Rectangle` del anexo no valida valores negativos; la prueba lo deja como hallazgo.
