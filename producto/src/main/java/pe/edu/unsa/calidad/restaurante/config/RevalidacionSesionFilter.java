package pe.edu.unsa.calidad.restaurante.config;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import java.io.IOException;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.filter.OncePerRequestFilter;
import pe.edu.unsa.calidad.restaurante.repository.UsuarioRepository;

/**
 * En cada solicitud con sesión comprueba que la cuenta siga activa y con el mismo rol. Así, desactivar un usuario
 * o cambiar su rol (RF-03) surte efecto de inmediato y no al expirar la sesión.
 */
public class RevalidacionSesionFilter extends OncePerRequestFilter {

    private final UsuarioRepository usuarios;

    public RevalidacionSesionFilter(UsuarioRepository usuarios) { this.usuarios = usuarios; }

    @Override
    protected boolean shouldNotFilter(HttpServletRequest request) {
        return !request.getRequestURI().startsWith(request.getContextPath() + "/api/")
                || request.getHeader("Authorization") != null;
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response, FilterChain cadena)
            throws ServletException, IOException {
        Authentication actual = SecurityContextHolder.getContext().getAuthentication();
        HttpSession sesion = request.getSession(false);
        if (sesion != null && actual != null && actual.isAuthenticated() && !"anonymousUser".equals(actual.getName())) {
            boolean vigente = usuarios.findByUsername(actual.getName())
                    .filter(u -> u.isActivo())
                    .map(u -> actual.getAuthorities().stream()
                            .anyMatch(a -> a.getAuthority().equals("ROLE_" + u.getRol().name())))
                    .orElse(false);
            if (!vigente) {
                sesion.invalidate();
                SecurityContextHolder.clearContext();
            }
        }
        cadena.doFilter(request, response);
    }
}
