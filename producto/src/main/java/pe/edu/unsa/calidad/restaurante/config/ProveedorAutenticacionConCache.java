package pe.edu.unsa.calidad.restaurante.config;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.security.authentication.BadCredentialsException;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.authentication.dao.DaoAuthenticationProvider;
import org.springframework.security.core.AuthenticationException;
import org.springframework.security.core.userdetails.UserDetails;

/**
 * MEJORA DE RENDIMIENTO (G08): evita repetir la comparacion BCrypt (~55 ms de CPU) en cada solicitud HTTP Basic.
 *
 * Diseno seguro:
 * - Solo se guarda un digest SHA-256 de (usuario + clave presentada + hash BCrypt almacenado); nunca la clave.
 * - El usuario se recarga de la base en CADA solicitud, de modo que desactivar un usuario o cambiar su hash
 *   surte efecto de inmediato (el hash almacenado forma parte de la clave de cache).
 * - Las entradas expiran (TTL) y el tamano esta acotado.
 * - Una clave incorrecta nunca entra en la cache y siempre se verifica con BCrypt completo.
 */
public class ProveedorAutenticacionConCache extends DaoAuthenticationProvider {

    private final Map<String, Long> verificaciones = new ConcurrentHashMap<>();
    private final long ttlMs;
    private final int maximo;

    public ProveedorAutenticacionConCache(long ttlMs, int maximo) {
        this.ttlMs = ttlMs;
        this.maximo = maximo;
    }

    @Override
    protected void additionalAuthenticationChecks(UserDetails usuario, UsernamePasswordAuthenticationToken token)
            throws AuthenticationException {
        if (token.getCredentials() == null) {
            throw new BadCredentialsException("Credenciales inválidas");
        }
        String clave = digest(usuario.getUsername() + "\0" + token.getCredentials() + "\0" + usuario.getPassword());
        long ahora = System.currentTimeMillis();
        Long vence = verificaciones.get(clave);
        if (vence != null && vence > ahora) {
            return;                                   // ya verificada recientemente con BCrypt
        }
        super.additionalAuthenticationChecks(usuario, token);   // BCrypt completo; lanza si no coincide
        if (verificaciones.size() >= maximo) {
            verificaciones.values().removeIf(v -> v <= ahora);
            if (verificaciones.size() >= maximo) {
                verificaciones.clear();
            }
        }
        verificaciones.put(clave, ahora + ttlMs);
    }

    /** Solo para pruebas y diagnostico. */
    public int tamanoCache() { return verificaciones.size(); }

    private static String digest(String texto) {
        try {
            return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(texto.getBytes(StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }
}
