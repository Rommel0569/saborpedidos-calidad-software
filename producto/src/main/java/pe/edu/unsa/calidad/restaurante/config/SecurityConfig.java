package pe.edu.unsa.calidad.restaurante.config;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.Set;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.http.HttpStatus;
import org.springframework.security.authentication.AuthenticationProvider;
import org.springframework.security.authentication.LockedException;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.core.userdetails.User;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.access.intercept.AuthorizationFilter;
import org.springframework.security.web.authentication.HttpStatusEntryPoint;
import org.springframework.security.web.csrf.CookieCsrfTokenRepository;
import org.springframework.security.web.csrf.CsrfException;
import org.springframework.security.web.csrf.CsrfTokenRequestAttributeHandler;
import pe.edu.unsa.calidad.restaurante.repository.UsuarioRepository;

/**
 * RF-01, RF-02, RF-20, RNF-02: sesión con cookie y protección CSRF para la interfaz React, HTTP Basic para la API
 * (JMeter y pruebas), y autorización por rol aplicada en el servidor. Los archivos de la interfaz son públicos;
 * todos los datos se piden a /api y ahí se controla el acceso.
 */
@Configuration
public class SecurityConfig {

    private static final Set<String> METODOS_SEGUROS = Set.of("GET", "HEAD", "OPTIONS", "TRACE");

    @Bean
    public PasswordEncoder passwordEncoder() { return new BCryptPasswordEncoder(); }

    @Bean
    public UserDetailsService userDetailsService(UsuarioRepository usuarios, IntentosLogin intentos) {
        return username -> usuarios.findByUsername(username)
                .map(u -> User.withUsername(u.getUsername())
                        .password(u.getPasswordHash())
                        .roles(u.getRol().name())
                        .disabled(!u.isActivo())
                        .accountLocked(intentos.bloqueado(u.getUsername()))
                        .build())
                .orElseThrow(() -> new UsernameNotFoundException("Credenciales inválidas"));
    }

    /**
     * Mejora G08: caché de verificación BCrypt (ver ProveedorAutenticacionConCache). Se puede desactivar con
     * restaurante.seguridad.cache-autenticacion=false para medir "antes/después" con el mismo código.
     */
    @Bean
    @ConditionalOnProperty(name = "restaurante.seguridad.cache-autenticacion", havingValue = "true", matchIfMissing = true)
    public AuthenticationProvider proveedorAutenticacion(UserDetailsService uds, PasswordEncoder encoder) {
        ProveedorAutenticacionConCache proveedor = new ProveedorAutenticacionConCache(300_000, 1_000);
        proveedor.setUserDetailsService(uds);
        proveedor.setPasswordEncoder(encoder);
        return proveedor;
    }

    @Bean
    public SecurityFilterChain filtros(HttpSecurity http, UsuarioRepository usuarios, IntentosLogin intentos)
            throws Exception {
        CsrfTokenRequestAttributeHandler manejadorCsrf = new CsrfTokenRequestAttributeHandler();
        http
            .csrf(csrf -> csrf
                .csrfTokenRepository(CookieCsrfTokenRepository.withHttpOnlyFalse())
                .csrfTokenRequestHandler(manejadorCsrf)
                .requireCsrfProtectionMatcher(SecurityConfig::exigeCsrf))
            .authorizeHttpRequests(a -> a
                .requestMatchers("/api/auth/csrf", "/api/auth/login").permitAll()
                .requestMatchers("/api/reportes/**", "/api/usuarios/**", "/api/auditoria/**").hasRole("ADMIN")
                .requestMatchers(HttpMethod.GET, "/api/productos/todos").hasRole("ADMIN")
                .requestMatchers(HttpMethod.PATCH, "/api/productos/*/agotado").hasAnyRole("COCINA", "ADMIN")
                .requestMatchers(HttpMethod.POST, "/api/mesas/*/cobro").hasRole("CAJERO")
                .requestMatchers(HttpMethod.POST, "/api/productos/**", "/api/categorias/**", "/api/mesas/**").hasRole("ADMIN")
                .requestMatchers(HttpMethod.PUT, "/api/productos/**", "/api/categorias/**").hasRole("ADMIN")
                .requestMatchers(HttpMethod.PATCH, "/api/productos/**", "/api/categorias/**").hasRole("ADMIN")
                .requestMatchers(HttpMethod.POST, "/api/pedidos").hasRole("MESERO")
                .requestMatchers(HttpMethod.POST, "/api/pedidos/*/pagos").hasRole("CAJERO")
                .requestMatchers("/api/**").authenticated()
                .anyRequest().permitAll())
            .formLogin(f -> f
                .loginPage("/login")
                .loginProcessingUrl("/api/auth/login")
                .successHandler((req, res, auth) -> res.setStatus(HttpServletResponse.SC_NO_CONTENT))
                .failureHandler((req, res, error) -> json(res, 401,
                        error instanceof LockedException || intentos.bloqueado(req.getParameter("username"))
                                ? "Demasiados intentos fallidos. Espere unos minutos e intente otra vez"
                                : "Credenciales inválidas"))
                .permitAll())
            // DEF-07: sin autenticar, la API responde SIEMPRE 401 (nunca redirige ni abre el diálogo del navegador)
            .httpBasic(b -> b.authenticationEntryPoint(new HttpStatusEntryPoint(HttpStatus.UNAUTHORIZED)))
            .logout(l -> l
                .logoutUrl("/api/auth/logout")
                .invalidateHttpSession(true)
                .logoutSuccessHandler((req, res, auth) -> res.setStatus(HttpServletResponse.SC_NO_CONTENT)))
            .exceptionHandling(e -> e
                .authenticationEntryPoint(new HttpStatusEntryPoint(HttpStatus.UNAUTHORIZED))
                .accessDeniedHandler((req, res, error) -> json(res, 403, error instanceof CsrfException
                        ? "La sesión cambió. Vuelva a intentar"
                        : "Su rol no tiene permiso para realizar esta operación")))
            .headers(h -> h.contentSecurityPolicy(c -> c.policyDirectives(
                    "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self' data:; "
                            + "object-src 'none'; frame-ancestors 'none'")))
            .addFilterBefore(new RevalidacionSesionFilter(usuarios), AuthorizationFilter.class);
        return http.build();
    }

    /**
     * El token se exige en toda escritura hecha con una sesión, y al iniciarla. Con HTTP Basic no hay cookie que un
     * tercero pueda aprovechar; sin sesión la petición es anónima y recibe 401.
     */
    private static boolean exigeCsrf(HttpServletRequest r) {
        if (METODOS_SEGUROS.contains(r.getMethod()) || esBasic(r)) {
            return false;
        }
        return r.getRequestedSessionId() != null || r.getRequestURI().endsWith("/api/auth/login");
    }

    private static boolean esBasic(HttpServletRequest r) {
        String cabecera = r.getHeader("Authorization");
        return cabecera != null && cabecera.regionMatches(true, 0, "Basic ", 0, 6);
    }

    private static void json(HttpServletResponse res, int estado, String mensaje) throws IOException {
        res.setStatus(estado);
        res.setContentType("application/json");
        res.setCharacterEncoding(StandardCharsets.UTF_8.name());
        res.getWriter().write("{\"estado\":" + estado + ",\"mensaje\":\"" + mensaje + "\"}");
    }
}
