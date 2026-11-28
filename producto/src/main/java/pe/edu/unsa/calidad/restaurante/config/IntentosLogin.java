package pe.edu.unsa.calidad.restaurante.config;

import java.time.Clock;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.context.event.EventListener;
import org.springframework.security.authentication.event.AuthenticationFailureBadCredentialsEvent;
import org.springframework.security.authentication.event.AuthenticationSuccessEvent;
import org.springframework.stereotype.Component;
import pe.edu.unsa.calidad.restaurante.service.AuditoriaService;

/**
 * Bloqueo temporal tras varios intentos fallidos y auditoría de los accesos rechazados (RNF-13).
 * El contador es por nombre de usuario, exista o no, para no revelar qué cuentas hay.
 */
@Component
public class IntentosLogin {

    static final int MAXIMO = 5;
    static final long BLOQUEO_MS = 5 * 60_000L;
    private static final int USUARIOS_VIGILADOS = 10_000;

    private record Estado(int fallos, long ultimo) { }

    private final Map<String, Estado> estados = new ConcurrentHashMap<>();
    private final AuditoriaService auditoria;
    private final Clock reloj;

    @Autowired
    public IntentosLogin(AuditoriaService auditoria) { this(auditoria, Clock.systemUTC()); }

    IntentosLogin(AuditoriaService auditoria, Clock reloj) {
        this.auditoria = auditoria;
        this.reloj = reloj;
    }

    public boolean bloqueado(String usuario) {
        Estado e = estados.get(clave(usuario));
        if (e == null) {
            return false;
        }
        if (reloj.millis() - e.ultimo() >= BLOQUEO_MS) {
            estados.remove(clave(usuario));
            return false;
        }
        return e.fallos() >= MAXIMO;
    }

    @EventListener
    public void alFallar(AuthenticationFailureBadCredentialsEvent evento) {
        fallo(String.valueOf(evento.getAuthentication().getName()));
    }

    @EventListener
    public void alAcertar(AuthenticationSuccessEvent evento) {
        estados.remove(clave(evento.getAuthentication().getName()));
    }

    void fallo(String usuario) {
        long ahora = reloj.millis();
        if (estados.size() >= USUARIOS_VIGILADOS) {
            estados.values().removeIf(e -> ahora - e.ultimo() >= BLOQUEO_MS);
        }
        estados.merge(clave(usuario), new Estado(1, ahora), (previo, nuevo) ->
                ahora - previo.ultimo() >= BLOQUEO_MS ? nuevo : new Estado(previo.fallos() + 1, ahora));
        String nombre = usuario.isBlank() ? "(vacío)" : usuario.substring(0, Math.min(usuario.length(), 40));
        auditoria.registrar(nombre, "ACCESO_RECHAZADO", "Sesion", null, "Credenciales inválidas");
    }

    private static String clave(String usuario) { return usuario == null ? "" : usuario.trim().toLowerCase(); }
}
