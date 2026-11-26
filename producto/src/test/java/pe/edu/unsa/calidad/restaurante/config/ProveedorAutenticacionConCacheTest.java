package pe.edu.unsa.calidad.restaurante.config;

import static org.junit.jupiter.api.Assertions.*;

import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.security.authentication.BadCredentialsException;
import org.springframework.security.authentication.DisabledException;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.userdetails.User;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;

/** Mejora de G08: la cache de verificacion no debe debilitar la seguridad (controles de la mejora). */
class ProveedorAutenticacionConCacheTest {

    final AtomicInteger comparaciones = new AtomicInteger();
    final BCryptPasswordEncoder bcrypt = new BCryptPasswordEncoder();
    String hashAlmacenado;
    boolean habilitado;
    ProveedorAutenticacionConCache proveedor;

    @BeforeEach
    void preparar() {
        comparaciones.set(0);
        hashAlmacenado = bcrypt.encode("secreta1");
        habilitado = true;
        PasswordEncoder contador = new PasswordEncoder() {
            public String encode(CharSequence raw) { return bcrypt.encode(raw); }
            public boolean matches(CharSequence raw, String enc) { comparaciones.incrementAndGet(); return bcrypt.matches(raw, enc); }
        };
        proveedor = new ProveedorAutenticacionConCache(60_000, 100);
        proveedor.setPasswordEncoder(contador);
        proveedor.setUserDetailsService(nombre -> {
            UserDetails u = User.withUsername(nombre).password(hashAlmacenado).roles("MESERO").disabled(!habilitado).build();
            return u;
        });
    }

    private UsernamePasswordAuthenticationToken peticion(String clave) {
        return UsernamePasswordAuthenticationToken.unauthenticated("mesero1", clave);
    }

    @Test
    @DisplayName("PU-53 [G08] la segunda autenticacion correcta no repite la comparacion BCrypt")
    void segundaVezUsaCache() {
        assertTrue(proveedor.authenticate(peticion("secreta1")).isAuthenticated());
        assertTrue(proveedor.authenticate(peticion("secreta1")).isAuthenticated());
        assertTrue(proveedor.authenticate(peticion("secreta1")).isAuthenticated());
        assertEquals(1, comparaciones.get(), "BCrypt debe ejecutarse una sola vez");
        assertEquals(1, proveedor.tamanoCache());
    }

    @Test
    @DisplayName("PU-54 [RF-01/G08] una clave incorrecta siempre se rechaza, aunque la correcta este en cache")
    void claveIncorrectaSiempreRechazada() {
        proveedor.authenticate(peticion("secreta1"));
        assertThrows(BadCredentialsException.class, () -> proveedor.authenticate(peticion("otra-clave")));
        assertThrows(BadCredentialsException.class, () -> proveedor.authenticate(peticion("otra-clave")));
        assertEquals(1, proveedor.tamanoCache(), "Las claves incorrectas no entran en la cache");
    }

    @Test
    @DisplayName("PU-55 [RF-03/G08] un usuario desactivado es rechazado de inmediato aunque este en cache")
    void desactivadoRechazadoAunqueEstenEnCache() {
        proveedor.authenticate(peticion("secreta1"));
        habilitado = false;
        assertThrows(DisabledException.class, () -> proveedor.authenticate(peticion("secreta1")));
    }

    @Test
    @DisplayName("PU-56 [G08] si cambia el hash almacenado (cambio de contrasena) la cache no sirve y se verifica de nuevo")
    void cambioDeHashInvalidaCache() {
        proveedor.authenticate(peticion("secreta1"));
        hashAlmacenado = bcrypt.encode("nueva-clave");
        assertThrows(BadCredentialsException.class, () -> proveedor.authenticate(peticion("secreta1")));
        assertTrue(proveedor.authenticate(peticion("nueva-clave")).isAuthenticated());
    }

    @Test
    @DisplayName("PU-57 [G08] la cache expira: tras el TTL se vuelve a verificar con BCrypt")
    void expiracion() throws InterruptedException {
        ProveedorAutenticacionConCache corto = new ProveedorAutenticacionConCache(50, 100);
        corto.setPasswordEncoder(new PasswordEncoder() {
            public String encode(CharSequence raw) { return bcrypt.encode(raw); }
            public boolean matches(CharSequence raw, String enc) { comparaciones.incrementAndGet(); return bcrypt.matches(raw, enc); }
        });
        corto.setUserDetailsService(nombre -> User.withUsername(nombre).password(hashAlmacenado).roles("MESERO").build());
        corto.authenticate(peticion("secreta1"));
        Thread.sleep(120);
        corto.authenticate(peticion("secreta1"));
        assertEquals(2, comparaciones.get());
    }

    @Test
    @DisplayName("PU-58 [G08] la cache esta acotada: al superar el maximo se depura")
    void acotada() {
        ProveedorAutenticacionConCache chico = new ProveedorAutenticacionConCache(60_000, 2);
        chico.setPasswordEncoder(bcrypt);
        chico.setUserDetailsService(nombre -> User.withUsername(nombre).password(hashAlmacenado).roles("MESERO").build());
        for (String u : new String[] {"a", "b", "c", "d"}) {
            chico.authenticate(UsernamePasswordAuthenticationToken.unauthenticated(u, "secreta1"));
        }
        assertTrue(chico.tamanoCache() <= 2, "Tamano de cache: " + chico.tamanoCache());
    }
}
