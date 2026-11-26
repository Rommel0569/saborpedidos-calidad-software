"""Genera los planes JMeter (.jmx) de G08 a partir de una descripcion declarativa.

Uso:  python generar_jmx.py <carpeta_salida>

Cada iteracion de un usuario virtual ejecuta un ciclo completo de los tres procesos del producto:
  T1 consultar menu, T2 consultar disponibilidad de mesas (transacciones criticas de lectura),
  T3 registrar pedido (transaccion critica de escritura), T4/T5 cocina, T6 entrega, T7 cobro.
Autenticacion: HTTP Basic por rol (mesero1, cocina1, cajero1). Cada hilo usa su propia mesa
(mesaBase + numero de hilo) para evitar competir artificialmente por el mismo registro.
"""
import base64
import sys
from pathlib import Path
from xml.sax.saxutils import escape

HOST, PORT = "localhost", "8080"
PENSAR_MS = 500


def basic(usuario, clave):
    return "Basic " + base64.b64encode(f"{usuario}:{clave}".encode()).decode()


AUTH = {
    "mesero": basic("mesero1", "mesero123"),
    "cocina": basic("cocina1", "cocina123"),
    "cajero": basic("cajero1", "cajero123"),
}


def q(valor):
    return escape(str(valor), {'"': "&quot;"})


def header_manager(rol, con_json):
    cabeceras = [("Authorization", AUTH[rol])]
    if con_json:
        cabeceras.append(("Content-Type", "application/json"))
    items = "".join(
        f'<elementProp name="" elementType="Header"><stringProp name="Header.name">{n}</stringProp>'
        f'<stringProp name="Header.value">{q(v)}</stringProp></elementProp>'
        for n, v in cabeceras
    )
    return (
        f'<HeaderManager guiclass="HeaderPanel" testclass="HeaderManager" testname="Cabeceras {rol}" enabled="true">'
        f'<collectionProp name="HeaderManager.headers">{items}</collectionProp></HeaderManager><hashTree/>'
    )


def assertion(codigo):
    return (
        '<ResponseAssertion guiclass="AssertionGui" testclass="ResponseAssertion" '
        f'testname="Codigo HTTP {codigo}" enabled="true"><collectionProp name="Asserion.test_strings">'
        f'<stringProp name="0">{codigo}</stringProp></collectionProp>'
        '<stringProp name="Assertion.custom_message"></stringProp>'
        '<stringProp name="Assertion.test_field">Assertion.response_code</stringProp>'
        '<boolProp name="Assertion.assume_success">false</boolProp>'
        '<intProp name="Assertion.test_type">8</intProp></ResponseAssertion><hashTree/>'
    )


def extractor_id():
    return (
        '<JSONPostProcessor guiclass="JSONPostProcessorGui" testclass="JSONPostProcessor" '
        'testname="Extraer id del pedido" enabled="true">'
        '<stringProp name="JSONPostProcessor.referenceNames">pedidoId</stringProp>'
        '<stringProp name="JSONPostProcessor.jsonPathExprs">$.id</stringProp>'
        '<stringProp name="JSONPostProcessor.match_numbers">1</stringProp>'
        '<stringProp name="JSONPostProcessor.defaultValues">0</stringProp></JSONPostProcessor><hashTree/>'
    )


def sampler(nombre, metodo, ruta, rol, esperado, cuerpo=None, extrae_id=False):
    if cuerpo is None:
        args = '<elementProp name="HTTPsampler.Arguments" elementType="Arguments" guiclass="HTTPArgumentsPanel" ' \
               'testclass="Arguments" testname="User Defined Variables" enabled="true">' \
               '<collectionProp name="Arguments.arguments"/></elementProp>'
        raw = "false"
    else:
        args = (
            '<elementProp name="HTTPsampler.Arguments" elementType="Arguments" guiclass="HTTPArgumentsPanel" '
            'testclass="Arguments" testname="User Defined Variables" enabled="true"><collectionProp name="Arguments.arguments">'
            '<elementProp name="" elementType="HTTPArgument"><boolProp name="HTTPArgument.always_encode">false</boolProp>'
            f'<stringProp name="Argument.value">{q(cuerpo)}</stringProp><stringProp name="Argument.metadata">=</stringProp>'
            '</elementProp></collectionProp></elementProp>'
        )
        raw = "true"
    hijos = header_manager(rol, cuerpo is not None) + assertion(esperado) + (extractor_id() if extrae_id else "")
    return (
        f'<HTTPSamplerProxy guiclass="HttpTestSampleGui" testclass="HTTPSamplerProxy" testname="{q(nombre)}" enabled="true">'
        f'<boolProp name="HTTPSampler.postBodyRaw">{raw}</boolProp>{args}'
        f'<stringProp name="HTTPSampler.path">{q(ruta)}</stringProp>'
        f'<stringProp name="HTTPSampler.method">{metodo}</stringProp>'
        '<boolProp name="HTTPSampler.follow_redirects">false</boolProp>'
        '<boolProp name="HTTPSampler.auto_redirects">false</boolProp>'
        '<boolProp name="HTTPSampler.use_keepalive">true</boolProp>'
        '<stringProp name="HTTPSampler.implementation">HttpClient4</stringProp>'
        '<stringProp name="HTTPSampler.connect_timeout">5000</stringProp>'
        '<stringProp name="HTTPSampler.response_timeout">10000</stringProp>'
        f'</HTTPSamplerProxy><hashTree>{hijos}</hashTree>'
    )


def ciclo(mesa_base):
    mesa = f"${{__intSum({mesa_base},${{__threadNum}})}}"
    pedido = '{"mesaId":' + mesa + ',"items":[{"productoId":3,"cantidad":2},{"productoId":7,"cantidad":1}]}'
    return "".join([
        sampler("T1 consultar menu", "GET", "/api/productos", "mesero", 200),
        sampler("T2 consultar disponibilidad", "GET", "/api/mesas", "mesero", 200),
        sampler("T3 registrar pedido", "POST", "/api/pedidos", "mesero", 201, pedido, True),
        sampler("T4 iniciar preparacion", "PATCH", "/api/pedidos/${pedidoId}/estado", "cocina", 200,
                '{"estado":"EN_PREPARACION"}'),
        sampler("T5 marcar listo", "PATCH", "/api/pedidos/${pedidoId}/estado", "cocina", 200, '{"estado":"LISTO"}'),
        sampler("T6 confirmar entrega", "PATCH", "/api/pedidos/${pedidoId}/estado", "mesero", 200,
                '{"estado":"ENTREGADO"}'),
        sampler("T7 cobrar y cerrar", "POST", "/api/pedidos/${pedidoId}/pagos", "cajero", 201, '{"monto":100}'),
    ])


def thread_group(nombre, usuarios, rampa, duracion, retardo, mesa_base):
    timer = (
        '<ConstantTimer guiclass="ConstantTimerGui" testclass="ConstantTimer" testname="Tiempo de pensar" enabled="true">'
        f'<stringProp name="ConstantTimer.delay">{PENSAR_MS}</stringProp></ConstantTimer><hashTree/>'
    )
    return (
        f'<ThreadGroup guiclass="ThreadGroupGui" testclass="ThreadGroup" testname="{q(nombre)}" enabled="true">'
        '<stringProp name="ThreadGroup.on_sample_error">continue</stringProp>'
        '<elementProp name="ThreadGroup.main_controller" elementType="LoopController" guiclass="LoopControlPanel" '
        'testclass="LoopController" testname="Loop Controller" enabled="true">'
        '<boolProp name="LoopController.continue_forever">false</boolProp><intProp name="LoopController.loops">-1</intProp>'
        f'</elementProp><stringProp name="ThreadGroup.num_threads">{usuarios}</stringProp>'
        f'<stringProp name="ThreadGroup.ramp_time">{rampa}</stringProp>'
        '<boolProp name="ThreadGroup.scheduler">true</boolProp>'
        f'<stringProp name="ThreadGroup.duration">{duracion}</stringProp>'
        f'<stringProp name="ThreadGroup.delay">{retardo}</stringProp>'
        '<boolProp name="ThreadGroup.same_user_on_next_iteration">true</boolProp></ThreadGroup>'
        f'<hashTree>{timer}{ciclo(mesa_base)}</hashTree>'
    )


def plan(nombre, grupos):
    cuerpo = "".join(thread_group(*g) for g in grupos)
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n<jmeterTestPlan version="1.2" properties="5.0" jmeter="5.6.3"><hashTree>'
        f'<TestPlan guiclass="TestPlanGui" testclass="TestPlan" testname="{q(nombre)}" enabled="true">'
        '<boolProp name="TestPlan.functional_mode">false</boolProp>'
        '<boolProp name="TestPlan.serialize_threadgroups">false</boolProp>'
        '<elementProp name="TestPlan.user_defined_variables" elementType="Arguments" guiclass="ArgumentsPanel" '
        'testclass="Arguments" testname="User Defined Variables" enabled="true"><collectionProp name="Arguments.arguments"/>'
        '</elementProp></TestPlan><hashTree>'
        '<ConfigTestElement guiclass="HttpDefaultsGui" testclass="ConfigTestElement" testname="HTTP Request Defaults" enabled="true">'
        '<elementProp name="HTTPsampler.Arguments" elementType="Arguments" guiclass="HTTPArgumentsPanel" testclass="Arguments" '
        'testname="User Defined Variables" enabled="true"><collectionProp name="Arguments.arguments"/></elementProp>'
        f'<stringProp name="HTTPSampler.domain">{HOST}</stringProp><stringProp name="HTTPSampler.port">{PORT}</stringProp>'
        '<stringProp name="HTTPSampler.protocol">http</stringProp></ConfigTestElement><hashTree/>'
        f'{cuerpo}</hashTree></hashTree></jmeterTestPlan>\n'
    )


# (nombre, usuarios, rampa_s, duracion_s, retardo_s, mesa_base)
ESCENARIOS = {
    # Prueba de humo (validar el plan antes de ejecutar los escenarios largos): 3 usuarios, 20 s.
    "humo": [("Humo 3 usuarios", 3, 2, 20, 0, 0)],
    # Carga esperada: 10 usuarios, 5 min, rampa 30 s.
    "carga": [("Carga esperada 10 usuarios", 10, 30, 300, 0, 0)],
    # Estres escalonado: 10, 25 y 50 usuarios, 3 min cada nivel, uno tras otro.
    "estres": [
        ("Estres nivel 1 - 10 usuarios", 10, 5, 180, 0, 0),
        ("Estres nivel 2 - 25 usuarios", 25, 5, 180, 180, 100),
        ("Estres nivel 3 - 50 usuarios", 50, 5, 180, 360, 200),
    ],
    # Pico: base de 10; a los 120 s suben 40 mas (rampa 10 s) hasta 50; a los 240 s vuelve a 10; fin a los 360 s.
    "pico": [
        ("Pico - base 10 usuarios", 10, 5, 360, 0, 0),
        ("Pico - 40 usuarios adicionales", 40, 10, 120, 120, 100),
    ],
    # Estabilidad: 10 usuarios durante 15 minutos.
    "estabilidad": [("Estabilidad 10 usuarios 15 min", 10, 30, 900, 0, 0)],
}

if __name__ == "__main__":
    salida = Path(sys.argv[1])
    salida.mkdir(parents=True, exist_ok=True)
    for clave, grupos in ESCENARIOS.items():
        (salida / f"{clave}.jmx").write_text(plan(f"Restaurante - {clave}", grupos), encoding="utf-8")
        print("generado", salida / f"{clave}.jmx")
