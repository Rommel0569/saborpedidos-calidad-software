package pe.edu.unsa.calidad.restaurante.web;

import static org.junit.jupiter.api.Assertions.*;

import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.client.TestRestTemplate;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpMethod;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.test.context.ActiveProfiles;

/**
 * Pruebas de seguridad de entradas (complemento de G06/G09): cadenas de inyeccion SQL, scripts y datos fuera de rango
 * enviados directamente a la API. Criterio comun: nunca hay error 5xx, nunca se expone una traza interna y el sistema
 * sigue funcionando despues del ataque.
 * Ejecucion: mvn test -Dtest=EntradasMaliciosasIT
 */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@ActiveProfiles("test")
class EntradasMaliciosasIT {

    @Autowired TestRestTemplate http;

    private ResponseEntity<String> llamar(String usuario, String clave, HttpMethod metodo, String ruta, String cuerpo) {
        HttpHeaders h = new HttpHeaders();
        h.setContentType(MediaType.APPLICATION_JSON);
        return http.withBasicAuth(usuario, clave).exchange(ruta, metodo, new HttpEntity<>(cuerpo, h), String.class);
    }

    private static void sinTrazaNiError5xx(ResponseEntity<String> r, String contexto) {
        assertFalse(r.getStatusCode().is5xxServerError(), contexto + " -> " + r.getStatusCode() + " " + r.getBody());
        String b = String.valueOf(r.getBody());
        assertFalse(b.contains("Exception") || b.contains("at pe.edu") || b.contains("java.") || b.contains("org.hibernate"),
                "Traza expuesta: " + b);
    }

    @SuppressWarnings("unchecked")
    private String categoriaExistente() {
        List<Map<String, Object>> menu = http.withBasicAuth("admin", "admin123")
                .getForObject("/api/productos", List.class);
        return String.valueOf(menu.get(0).get("categoria"));
    }

    @ParameterizedTest(name = "MI-01 [RNF-02] inyeccion SQL en el nombre del producto: {0}")
    @ValueSource(strings = {
            "'; DROP TABLE producto; --",
            "' OR '1'='1",
            "Robert'); DELETE FROM usuario; --",
            "1; UPDATE producto SET precio=0",
    })
    void inyeccionSqlEnNombreDeProducto(String carga) {
        String cuerpo = "{\"nombre\":\"" + carga.replace("\\", "\\\\").replace("\"", "\\\"")
                + "\",\"precio\":10.00,\"categoria\":\"" + categoriaExistente() + "\"}";
        ResponseEntity<String> r = llamar("admin", "admin123", HttpMethod.POST, "/api/productos", cuerpo);
        sinTrazaNiError5xx(r, carga);

        // El sistema sigue sano: el menu responde, las tablas existen y los usuarios siguen pudiendo ingresar.
        assertEquals(200, llamar("admin", "admin123", HttpMethod.GET, "/api/productos/todos", null).getStatusCode().value());
        assertEquals(200, llamar("mesero1", "mesero123", HttpMethod.GET, "/api/productos", null).getStatusCode().value());
        assertEquals(200, llamar("admin", "admin123", HttpMethod.GET, "/api/usuarios", null).getStatusCode().value());
    }

    @Test
    @DisplayName("MI-02 [RNF-02] un script en el nombre se trata como dato: JSON, sin sniffing y con politica CSP")
    void scriptEnNombreSeTrataComoDato() {
        String carga = "<script>alert(1)</script>";
        String cuerpo = "{\"nombre\":\"" + carga + "\",\"precio\":9.50,\"categoria\":\"" + categoriaExistente() + "\"}";
        ResponseEntity<String> r = llamar("admin", "admin123", HttpMethod.POST, "/api/productos", cuerpo);
        sinTrazaNiError5xx(r, carga);
        if (r.getStatusCode().is2xxSuccessful()) {
            assertTrue(String.valueOf(r.getHeaders().getContentType()).contains("json"),
                    "La API debe responder JSON y no HTML: " + r.getHeaders().getContentType());
        }
        ResponseEntity<String> menu = llamar("mesero1", "mesero123", HttpMethod.GET, "/api/productos", null);
        assertEquals("nosniff", menu.getHeaders().getFirst("X-Content-Type-Options"));
        assertNotNull(menu.getHeaders().getFirst("Content-Security-Policy"), "Falta la politica de seguridad de contenido");
    }

    @ParameterizedTest(name = "MI-03 [RNF-16] reporte con fechas invalidas: desde={0}")
    @ValueSource(strings = {"abc", "2026-13-45", "2026-02-30", "'; DROP TABLE pago;--", "9999999999"})
    void reporteConFechasInvalidas(String desde) {
        ResponseEntity<String> r = llamar("admin", "admin123", HttpMethod.GET,
                "/api/reportes/ventas?desde=" + desde.replace(" ", "%20").replace("'", "%27").replace(";", "%3B")
                        + "&hasta=2026-12-31", null);
        sinTrazaNiError5xx(r, desde);
        assertTrue(r.getStatusCode().is4xxClientError(), "Debe rechazarse con 4xx: " + r.getStatusCode());
        assertTrue(String.valueOf(r.getBody()).contains("mensaje"));
    }

    @Test
    @DisplayName("MI-04 [RF-18] reporte con rango invertido o sin fechas: respuesta 400 controlada")
    void reporteConRangoInvalido() {
        ResponseEntity<String> invertido = llamar("admin", "admin123", HttpMethod.GET,
                "/api/reportes/ventas?desde=2026-12-31&hasta=2026-01-01", null);
        sinTrazaNiError5xx(invertido, "rango invertido");
        assertEquals(400, invertido.getStatusCode().value());
        ResponseEntity<String> sinFechas = llamar("admin", "admin123", HttpMethod.GET, "/api/reportes/ventas", null);
        sinTrazaNiError5xx(sinFechas, "sin fechas");
        assertEquals(400, sinFechas.getStatusCode().value());
    }

    @ParameterizedTest(name = "MI-05 [RF-03] creacion de usuario con datos invalidos: {0}")
    @ValueSource(strings = {
            "{\"username\":\"\",\"password\":\"clave123\",\"nombre\":\"Vacio\",\"rol\":\"MESERO\"}",
            "{\"username\":\"corto\",\"password\":\"123\",\"nombre\":\"Clave corta\",\"rol\":\"MESERO\"}",
            "{\"username\":\"sinrol\",\"password\":\"clave123\",\"nombre\":\"Sin rol\"}",
            "{\"username\":\"rolfalso\",\"password\":\"clave123\",\"nombre\":\"Rol falso\",\"rol\":\"SUPERUSUARIO\"}",
            "{\"username\":\"admin' OR '1'='1\",\"password\":\"clave123\",\"nombre\":\"Inyeccion\",\"rol\":\"ADMINISTRADOR\"}",
    })
    void usuarioConDatosInvalidos(String cuerpo) {
        ResponseEntity<String> r = llamar("admin", "admin123", HttpMethod.POST, "/api/usuarios", cuerpo);
        sinTrazaNiError5xx(r, cuerpo);
        assertNotEquals(500, r.getStatusCode().value());
    }

    @Test
    @DisplayName("MI-06 [RNF-02] ingresar con una cadena de inyeccion como usuario no abre sesion")
    void inyeccionEnElIngreso() {
        for (String usuario : List.of("admin' --", "' OR '1'='1", "admin\" OR \"\"=\"")) {
            ResponseEntity<String> r = llamar(usuario, "cualquiera", HttpMethod.GET, "/api/mesas", null);
            assertEquals(401, r.getStatusCode().value(), usuario);
        }
        assertEquals(200, llamar("admin", "admin123", HttpMethod.GET, "/api/mesas", null).getStatusCode().value());
    }
}
