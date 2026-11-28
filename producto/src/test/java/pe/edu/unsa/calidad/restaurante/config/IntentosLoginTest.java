package pe.edu.unsa.calidad.restaurante.config;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

import java.time.Clock;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import pe.edu.unsa.calidad.restaurante.service.AuditoriaService;

/** Bloqueo temporal por intentos fallidos y auditoria de accesos rechazados. */
class IntentosLoginTest {

    private static class Reloj extends Clock {
        long ahora = 1_000_000L;
        @Override public ZoneId getZone() { return ZoneOffset.UTC; }
        @Override public Clock withZone(ZoneId zona) { return this; }
        @Override public Instant instant() { return Instant.ofEpochMilli(ahora); }
    }

    private final AuditoriaService auditoria = mock(AuditoriaService.class);
    private final Reloj reloj = new Reloj();
    private final IntentosLogin intentos = new IntentosLogin(auditoria, reloj);

    @Test
    @DisplayName("PU-71 [RF-01] cinco fallos seguidos bloquean la cuenta; cuatro no")
    void bloqueoAlQuintoFallo() {
        for (int i = 0; i < 4; i++) {
            intentos.fallo("mesero1");
        }
        assertFalse(intentos.bloqueado("mesero1"));
        intentos.fallo("MESERO1 ");
        assertTrue(intentos.bloqueado("mesero1"));
        assertFalse(intentos.bloqueado("cocina1"));
    }

    @Test
    @DisplayName("PU-72 [RF-01] el bloqueo termina a los cinco minutos")
    void bloqueoTemporal() {
        for (int i = 0; i < 5; i++) {
            intentos.fallo("u");
        }
        reloj.ahora += IntentosLogin.BLOQUEO_MS - 1;
        assertTrue(intentos.bloqueado("u"));
        reloj.ahora += 1;
        assertFalse(intentos.bloqueado("u"));
        intentos.fallo("u");
        assertFalse(intentos.bloqueado("u"), "El contador empieza de cero");
    }

    @Test
    @DisplayName("PU-73 [RNF-13] cada acceso rechazado queda auditado sin la clave")
    void auditaElRechazo() {
        intentos.fallo("x".repeat(60));
        intentos.fallo("");
        verify(auditoria).registrar(eq("x".repeat(40)), eq("ACCESO_RECHAZADO"), eq("Sesion"), isNull(), anyString());
        verify(auditoria, times(2)).registrar(anyString(), eq("ACCESO_RECHAZADO"), eq("Sesion"), isNull(), anyString());
    }
}
