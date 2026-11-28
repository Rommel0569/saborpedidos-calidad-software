package pe.edu.unsa.calidad.restaurante.web;

import java.security.Principal;
import java.util.Map;
import org.springframework.security.web.csrf.CsrfToken;
import org.springframework.web.bind.annotation.*;
import pe.edu.unsa.calidad.restaurante.model.Usuario;
import pe.edu.unsa.calidad.restaurante.service.UsuarioService;

/** Datos de la sesión. El inicio y cierre de sesión (POST /api/auth/login y /logout) los atiende Spring Security. */
@RestController
@RequestMapping("/api/auth")
public class AuthController {

    private final UsuarioService usuarios;

    public AuthController(UsuarioService usuarios) { this.usuarios = usuarios; }

    /** Entrega el token CSRF (y su cookie) que la interfaz debe devolver en cada operación de escritura. */
    @GetMapping("/csrf")
    public Map<String, String> csrf(CsrfToken token) {
        return Map.of("cabecera", token.getHeaderName(), "token", token.getToken());
    }

    @GetMapping("/me")
    public Map<String, Object> yo(Principal principal) {
        Usuario u = usuarios.porUsername(principal.getName());
        return Map.of("username", u.getUsername(), "nombre", u.getNombre(), "rol", u.getRol().name());
    }
}
