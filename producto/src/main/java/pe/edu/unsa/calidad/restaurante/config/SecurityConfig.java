package pe.edu.unsa.calidad.restaurante.config;

import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.authentication.AuthenticationProvider;
import org.springframework.http.HttpMethod;
import org.springframework.http.HttpStatus;
import org.springframework.security.web.authentication.HttpStatusEntryPoint;
import org.springframework.security.web.util.matcher.AntPathRequestMatcher;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.core.userdetails.User;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.web.SecurityFilterChain;
import pe.edu.unsa.calidad.restaurante.repository.UsuarioRepository;

/**
 * RF-01, RF-02, RF-20, RNF-02: autenticacion por formulario (UI) y HTTP Basic (API para JMeter),
 * autorizacion por rol aplicada en el servidor.
 */
@Configuration
public class SecurityConfig {

    @Bean
    public PasswordEncoder passwordEncoder() { return new BCryptPasswordEncoder(); }

    @Bean
    public UserDetailsService userDetailsService(UsuarioRepository usuarios) {
        return username -> usuarios.findByUsername(username)
                .map(u -> User.withUsername(u.getUsername())
                        .password(u.getPasswordHash())
                        .roles(u.getRol().name())
                        .disabled(!u.isActivo())
                        .build())
                .orElseThrow(() -> new UsernameNotFoundException("Credenciales invalidas"));
    }

    /**
     * Mejora G08: cache de verificacion BCrypt (ver ProveedorAutenticacionConCache). Se puede desactivar con
     * restaurante.seguridad.cache-autenticacion=false para medir "antes/despues" con el mismo codigo.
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
    public SecurityFilterChain filtros(HttpSecurity http) throws Exception {
        http
            .csrf(csrf -> csrf.ignoringRequestMatchers("/api/**"))
            .authorizeHttpRequests(a -> a
                .requestMatchers("/login", "/acceso-denegado", "/css/**", "/error", "/actuator/health").permitAll()
                .requestMatchers("/admin/**", "/api/reportes/**", "/api/usuarios/**").hasRole("ADMIN")
                .requestMatchers(HttpMethod.POST, "/api/productos").hasRole("ADMIN")
                .requestMatchers("/mesero/**").hasRole("MESERO")
                .requestMatchers("/cocina/**").hasRole("COCINA")
                .requestMatchers("/caja/**").hasRole("CAJERO")
                .requestMatchers(HttpMethod.POST, "/api/pedidos").hasRole("MESERO")
                .requestMatchers(HttpMethod.POST, "/api/pedidos/*/pagos").hasRole("CAJERO")
                .anyRequest().authenticated())
            .formLogin(f -> f.loginPage("/login").defaultSuccessUrl("/", true).permitAll())
            .httpBasic(Customizer.withDefaults())
            .logout(l -> l.logoutUrl("/logout").logoutSuccessUrl("/login?logout").invalidateHttpSession(true))
            // DEF-07: la API devuelve SIEMPRE 401 sin autenticar (nunca un redirect a la pagina de login)
            .exceptionHandling(e -> e
                .defaultAuthenticationEntryPointFor(new HttpStatusEntryPoint(HttpStatus.UNAUTHORIZED), new AntPathRequestMatcher("/api/**"))
                .accessDeniedPage("/acceso-denegado"));
        return http.build();
    }
}
