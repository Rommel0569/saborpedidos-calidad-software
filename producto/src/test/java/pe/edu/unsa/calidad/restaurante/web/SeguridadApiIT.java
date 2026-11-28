package pe.edu.unsa.calidad.restaurante.web;

import static org.junit.jupiter.api.Assertions.*;

import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.client.TestRestTemplate;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpMethod;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.test.context.ActiveProfiles;
import pe.edu.unsa.calidad.restaurante.model.Rol;
import pe.edu.unsa.calidad.restaurante.service.UsuarioService;

/**
 * Control G06 "autorizacion por roles" - evidencia de RNF-02 (100 % de accesos sin permiso son rechazados por el SERVIDOR,
 * invocando HTTP directamente, sin pasar por la interfaz). Tambien valida RF-01 y RF-03 en la API.
 */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@ActiveProfiles("test")
class SeguridadApiIT {

    @Autowired TestRestTemplate http;
    @Autowired UsuarioService usuarios;

    private static final String PEDIDO = "{\"mesaId\":1,\"items\":[{\"productoId\":3,\"cantidad\":1}]}";

    private ResponseEntity<String> llamar(String usuario, String clave, HttpMethod metodo, String ruta, String cuerpo) {
        HttpHeaders h = new HttpHeaders();
        h.setContentType(MediaType.APPLICATION_JSON);
        TestRestTemplate cliente = usuario.isEmpty() ? http : http.withBasicAuth(usuario, clave);
        return cliente.exchange(ruta, metodo, new HttpEntity<>(cuerpo, h), String.class);
    }

    @ParameterizedTest(name = "SG-01 [RNF-02] {0}/{1} {2} {3} -> {4}")
    @CsvSource(delimiter = '|', value = {
            // usuario | clave | metodo | ruta | esperado
            " | | GET | /api/productos | 401",
            " | | GET | /api/mesas | 401",
            " | | POST | /api/pedidos | 401",
            " | | GET | /api/reportes/ventas?desde=2026-01-01&hasta=2026-12-31 | 401",
            "mesero1 | clave-mala | GET | /api/productos | 401",
            "cajero1 | mesero123 | GET | /api/productos | 401",
            "mesero1 | mesero123 | GET | /api/reportes/ventas?desde=2026-01-01&hasta=2026-12-31 | 403",
            "mesero1 | mesero123 | POST | /api/productos | 403",
            "mesero1 | mesero123 | POST | /api/pedidos/1/pagos | 403",
            "cajero1 | cajero123 | POST | /api/pedidos | 403",
            "cajero1 | cajero123 | POST | /api/productos | 403",
            "cajero1 | cajero123 | GET | /api/reportes/ventas?desde=2026-01-01&hasta=2026-12-31 | 403",
            "cocina1 | cocina123 | POST | /api/pedidos | 403",
            "cocina1 | cocina123 | POST | /api/pedidos/1/pagos | 403",
            "cocina1 | cocina123 | GET | /api/reportes/ventas?desde=2026-01-01&hasta=2026-12-31 | 403",
            "admin | admin123 | POST | /api/pedidos | 403",
            "admin | admin123 | POST | /api/pedidos/1/pagos | 403",
            "mesero1 | mesero123 | POST | /api/mesas/1/cobro | 403",
            "admin | admin123 | POST | /api/mesas/1/cobro | 403",
            "cajero1 | cajero123 | POST | /api/mesas | 403",
    })
    void accesoRestringidoRechazado(String usuario, String clave, String metodo, String ruta, int esperado) {
        String cuerpo = metodo.equals("POST") && ruta.equals("/api/pedidos") ? PEDIDO : "{}";
        ResponseEntity<String> r = llamar(usuario == null ? "" : usuario.trim(), clave == null ? "" : clave.trim(),
                HttpMethod.valueOf(metodo.trim()), ruta.trim(), cuerpo);
        assertEquals(esperado, r.getStatusCode().value(), "Respuesta: " + r.getBody());
    }

    @Test
    @DisplayName("SG-02 [RNF-02] un acceso rechazado NO modifica datos: el pedido del cajero no se crea")
    void rechazoNoModificaDatos() {
        ResponseEntity<String> antes = llamar("admin", "admin123", HttpMethod.GET, "/api/pedidos", null);
        assertEquals(403, llamar("cajero1", "cajero123", HttpMethod.POST, "/api/pedidos", PEDIDO).getStatusCode().value());
        ResponseEntity<String> despues = llamar("admin", "admin123", HttpMethod.GET, "/api/pedidos", null);
        assertEquals(antes.getBody(), despues.getBody());
    }

    @Test
    @DisplayName("SG-03 [RF-02] los roles autorizados SI acceden a sus rutas")
    void rolesAutorizadosAccedenAsuRuta() {
        assertEquals(200, llamar("mesero1", "mesero123", HttpMethod.GET, "/api/productos", null).getStatusCode().value());
        assertEquals(200, llamar("admin", "admin123", HttpMethod.GET,
                "/api/reportes/ventas?desde=2026-01-01&hasta=2026-12-31", null).getStatusCode().value());
        assertEquals(201, llamar("mesero1", "mesero123", HttpMethod.POST, "/api/pedidos",
                "{\"mesaId\":9,\"items\":[{\"productoId\":3,\"cantidad\":1}]}").getStatusCode().value());
    }

    @Test
    @DisplayName("SG-04 [RF-03] un usuario desactivado no puede autenticarse")
    void usuarioDesactivadoNoEntra() {
        var u = usuarios.crear("temporal1", "clave-temporal", "Temporal", Rol.MESERO, "admin");
        assertEquals(200, llamar("temporal1", "clave-temporal", HttpMethod.GET, "/api/productos", null).getStatusCode().value());
        usuarios.cambiarActivo(u.getId(), false, "admin");
        assertEquals(401, llamar("temporal1", "clave-temporal", HttpMethod.GET, "/api/productos", null).getStatusCode().value());
    }

    @Test
    @DisplayName("SG-05 [RNF-16] entradas invalidas devuelven respuesta controlada sin traza interna")
    void erroresControlados() {
        List<String> cuerpos = List.of("{malo", "{\"mesaId\":null,\"items\":[]}", "{\"mesaId\":1,\"items\":[{\"productoId\":3,\"cantidad\":-5}]}",
                "{\"mesaId\":999,\"items\":[{\"productoId\":3,\"cantidad\":1}]}",
                "{\"mesaId\":3,\"items\":[{\"productoId\":9,\"cantidad\":1}]}");
        for (String c : cuerpos) {
            ResponseEntity<String> r = llamar("mesero1", "mesero123", HttpMethod.POST, "/api/pedidos", c);
            assertTrue(r.getStatusCode().is4xxClientError(), c + " -> " + r.getStatusCode());
            String b = String.valueOf(r.getBody());
            assertFalse(b.contains("Exception") || b.contains("at pe.edu") || b.contains("java."), "Traza expuesta: " + b);
            assertTrue(b.contains("mensaje"), b);
        }
    }

    @Test
    @DisplayName("SG-06 [RNF-14] las contrasenas se guardan con hash BCrypt, no en texto plano")
    void contrasenaConHash() {
        var u = usuarios.porUsername("mesero1");
        assertNotEquals("mesero123", u.getPasswordHash());
        assertTrue(u.getPasswordHash().startsWith("$2"), "No parece BCrypt: " + u.getPasswordHash());
        Map<String, Object> yo = http.withBasicAuth("mesero1", "mesero123").getForObject("/api/auth/me", Map.class);
        assertEquals("mesero1", yo.get("username"));
        assertFalse(yo.containsKey("passwordHash"));
    }

    @Test
    @DisplayName("SG-07 [RNF-02] con sesion, una escritura sin token CSRF se rechaza y con token se acepta")
    void csrfObligatorioConSesion() {
        Sesion s = ingresar("admin", "admin123");
        HttpHeaders sinToken = new HttpHeaders();
        sinToken.set(HttpHeaders.COOKIE, s.cookies());
        sinToken.setContentType(MediaType.APPLICATION_JSON);
        var rechazado = http.exchange("/api/categorias", HttpMethod.POST,
                new HttpEntity<>("{\"nombre\":\"Sin token\"}", sinToken), String.class);
        assertEquals(403, rechazado.getStatusCode().value());
        var aceptado = http.exchange("/api/categorias", HttpMethod.POST,
                new HttpEntity<>("{\"nombre\":\"Con token\"}", s.cabeceras()), String.class);
        assertEquals(201, aceptado.getStatusCode().value(), aceptado.getBody());
    }

    @Test
    @DisplayName("SG-08 [RF-03] cambiar el rol de un usuario corta su sesion abierta")
    void sesionRevocada() {
        var u = usuarios.crear("temporal2", "clave-temporal", "Temporal", Rol.MESERO, "admin");
        Sesion s = ingresar("temporal2", "clave-temporal");
        var lectura = new HttpEntity<Void>(s.cabeceras());
        assertEquals(200, http.exchange("/api/mesas", HttpMethod.GET, lectura, String.class).getStatusCode().value());
        usuarios.cambiarRol(u.getId(), Rol.COCINA, "admin");
        assertEquals(401, http.exchange("/api/mesas", HttpMethod.GET, lectura, String.class).getStatusCode().value());
    }

    @Test
    @DisplayName("SG-09 [RF-01] tras cinco intentos fallidos la cuenta queda bloqueada temporalmente")
    void bloqueoPorIntentos() {
        usuarios.crear("temporal3", "clave-temporal", "Temporal", Rol.MESERO, "admin");
        for (int i = 0; i < 5; i++) {
            assertEquals(401, llamar("temporal3", "mala", HttpMethod.GET, "/api/mesas", null).getStatusCode().value());
        }
        assertEquals(401, llamar("temporal3", "clave-temporal", HttpMethod.GET, "/api/mesas", null).getStatusCode().value());
    }

    @Test
    @DisplayName("SG-10 [RF-03/04/23] solo el administrador gestiona usuarios, productos y categorias")
    void escriturasDeAdministracion() {
        String[][] rutas = {{"GET", "/api/usuarios"}, {"POST", "/api/usuarios"}, {"PUT", "/api/productos/1"},
                {"PUT", "/api/categorias/1"}, {"POST", "/api/categorias"}, {"POST", "/api/mesas"}, {"GET", "/api/auditoria"},
                {"GET", "/api/productos/todos"}, {"GET", "/api/reportes/ventas/csv?desde=2026-01-01&hasta=2026-12-31"}};
        for (String[] r : rutas) {
            assertEquals(403, llamar("mesero1", "mesero123", HttpMethod.valueOf(r[0]), r[1], "{}").getStatusCode().value(), r[1]);
        }
    }

    private record Sesion(String cookies, HttpHeaders cabeceras) { }

    /** Reproduce lo que hace la interfaz: pide el token CSRF, inicia sesion y vuelve a pedirlo. */
    private Sesion ingresar(String usuario, String clave) {
        var inicial = http.getForEntity("/api/auth/csrf", Map.class);
        HttpHeaders h = new HttpHeaders();
        h.setContentType(MediaType.APPLICATION_FORM_URLENCODED);
        h.set(HttpHeaders.COOKIE, cookie(inicial.getHeaders(), "XSRF-TOKEN"));
        h.set("X-XSRF-TOKEN", String.valueOf(inicial.getBody().get("token")));
        var login = http.exchange("/api/auth/login", HttpMethod.POST,
                new HttpEntity<>("username=" + usuario + "&password=" + clave, h), String.class);
        assertEquals(204, login.getStatusCode().value(), login.getBody());
        String sesion = cookie(login.getHeaders(), "JSESSIONID");
        HttpHeaders conSesion = new HttpHeaders();
        conSesion.set(HttpHeaders.COOKIE, sesion);
        var nuevo = http.exchange("/api/auth/csrf", HttpMethod.GET, new HttpEntity<>(conSesion), Map.class);
        String cookies = sesion + "; " + cookie(nuevo.getHeaders(), "XSRF-TOKEN");
        HttpHeaders cabeceras = new HttpHeaders();
        cabeceras.setContentType(MediaType.APPLICATION_JSON);
        cabeceras.set(HttpHeaders.COOKIE, cookies);
        cabeceras.set("X-XSRF-TOKEN", String.valueOf(nuevo.getBody().get("token")));
        return new Sesion(cookies, cabeceras);
    }

    private static String cookie(HttpHeaders h, String nombre) {
        return h.getOrEmpty(HttpHeaders.SET_COOKIE).stream().map(c -> c.split(";", 2)[0])
                .filter(c -> c.startsWith(nombre + "=") && c.length() > nombre.length() + 1)
                .reduce((a, b) -> b).orElseThrow(() -> new AssertionError("Falta la cookie " + nombre));
    }

    @Test
    @DisplayName("SG-11 [RF-08/16] la API rechaza adicionales en mesa libre y cobros de mesas sin cuenta")
    void reglasDeSalonEnLaApi() {
        String adicional = "{\"mesaId\":19,\"adicional\":true,\"items\":[{\"productoId\":3,\"cantidad\":1}]}";
        assertEquals(409, llamar("mesero1", "mesero123", HttpMethod.POST, "/api/pedidos", adicional).getStatusCode().value());
        assertEquals(409, llamar("cajero1", "cajero123", HttpMethod.POST, "/api/mesas/19/cobro", "{\"monto\":10}")
                .getStatusCode().value());
    }
}
