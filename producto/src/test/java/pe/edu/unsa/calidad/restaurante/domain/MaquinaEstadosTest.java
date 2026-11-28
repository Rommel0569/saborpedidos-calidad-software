package pe.edu.unsa.calidad.restaurante.domain;

import static org.junit.jupiter.api.Assertions.*;
import static pe.edu.unsa.calidad.restaurante.model.EstadoPedido.*;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import pe.edu.unsa.calidad.restaurante.model.EstadoPedido;
import pe.edu.unsa.calidad.restaurante.model.Rol;

/** Componente 2: maquina de estados. Requisitos RF-12, RF-13, RF-14, RF-15. Riesgo R-02 (acceso indebido). */
class MaquinaEstadosTest {

    @ParameterizedTest(name = "PU-09 [RF-12/13/14] transicion valida {0} -> {1} por {2}")
    @CsvSource({"PENDIENTE,EN_PREPARACION,COCINA", "EN_PREPARACION,LISTO,COCINA", "LISTO,ENTREGADO,MESERO"})
    void transicionesValidas(EstadoPedido desde, EstadoPedido hacia, Rol rol) {
        assertDoesNotThrow(() -> MaquinaEstados.validarTransicion(desde, hacia, rol));
    }

    @Test
    @DisplayName("PU-10 [RF-15] saltar PENDIENTE -> ENTREGADO es rechazado con 409")
    void saltoInvalido() {
        ReglaNegocioException e = assertThrows(ReglaNegocioException.class,
                () -> MaquinaEstados.validarTransicion(PENDIENTE, ENTREGADO, Rol.MESERO));
        assertEquals(409, e.getEstadoHttp());
        assertTrue(e.getMessage().contains("siguiente estado válido es EN_PREPARACION"), e.getMessage());
    }

    @Test
    @DisplayName("PU-11 [RF-15] retroceder LISTO -> EN_PREPARACION es rechazado")
    void retroceso() {
        assertThrows(ReglaNegocioException.class,
                () -> MaquinaEstados.validarTransicion(LISTO, EN_PREPARACION, Rol.COCINA));
    }

    @Test
    @DisplayName("PU-12 [RF-15] repetir la misma transicion es rechazado")
    void transicionRepetida() {
        assertThrows(ReglaNegocioException.class,
                () -> MaquinaEstados.validarTransicion(EN_PREPARACION, EN_PREPARACION, Rol.COCINA));
    }

    @Test
    @DisplayName("PU-13 [RF-02] el mesero no puede marcar un pedido como listo (403)")
    void rolIncorrectoCocina() {
        ReglaNegocioException e = assertThrows(ReglaNegocioException.class,
                () -> MaquinaEstados.validarTransicion(EN_PREPARACION, LISTO, Rol.MESERO));
        assertEquals(403, e.getEstadoHttp());
    }

    @Test
    @DisplayName("PU-14 [RF-14] cocina no puede confirmar la entrega (403)")
    void rolIncorrectoEntrega() {
        ReglaNegocioException e = assertThrows(ReglaNegocioException.class,
                () -> MaquinaEstados.validarTransicion(LISTO, ENTREGADO, Rol.COCINA));
        assertEquals(403, e.getEstadoHttp());
    }

    @Test
    @DisplayName("PU-15 [RF-17] un pedido cerrado no admite cambios y el cierre solo ocurre por cobro")
    void cerrado() {
        assertThrows(ReglaNegocioException.class,
                () -> MaquinaEstados.validarTransicion(CERRADO, LISTO, Rol.COCINA));
        assertThrows(ReglaNegocioException.class,
                () -> MaquinaEstados.validarTransicion(ENTREGADO, CERRADO, Rol.CAJERO));
    }

    @Test
    @DisplayName("PU-16 [RF-15] parametros nulos lanzan excepcion 400")
    void nulos() {
        assertEquals(400, assertThrows(ReglaNegocioException.class,
                () -> MaquinaEstados.validarTransicion(null, LISTO, Rol.COCINA)).getEstadoHttp());
    }

    @Test
    @DisplayName("PU-17 [RF-12..14] orden estricto de estados y rol responsable")
    void ordenYResponsables() {
        assertEquals(EN_PREPARACION, MaquinaEstados.siguiente(PENDIENTE));
        assertEquals(LISTO, MaquinaEstados.siguiente(EN_PREPARACION));
        assertEquals(ENTREGADO, MaquinaEstados.siguiente(LISTO));
        assertEquals(CERRADO, MaquinaEstados.siguiente(ENTREGADO));
        assertNull(MaquinaEstados.siguiente(CERRADO));
        assertEquals(Rol.COCINA, MaquinaEstados.rolResponsable(LISTO));
        assertEquals(Rol.MESERO, MaquinaEstados.rolResponsable(ENTREGADO));
        assertEquals(Rol.CAJERO, MaquinaEstados.rolResponsable(CERRADO));
        assertNull(MaquinaEstados.rolResponsable(PENDIENTE));
    }

    // ---- CC-01 (RF-25): anulacion de pedidos PENDIENTES

    @Test
    @DisplayName("PU-59 [RF-25/CC-01] el mesero puede anular un pedido PENDIENTE")
    void anularPendienteValido() {
        assertDoesNotThrow(() -> MaquinaEstados.validarTransicion(PENDIENTE, ANULADO, Rol.MESERO));
        assertEquals(Rol.MESERO, MaquinaEstados.rolResponsable(ANULADO));
        assertNull(MaquinaEstados.siguiente(ANULADO));
    }

    @ParameterizedTest(name = "PU-60 [RF-25/CC-01] no se puede anular un pedido {0}")
    @CsvSource({"EN_PREPARACION", "LISTO", "ENTREGADO"})
    void anularFueraDePendienteRechazado(EstadoPedido actual) {
        ReglaNegocioException e = assertThrows(ReglaNegocioException.class,
                () -> MaquinaEstados.validarTransicion(actual, ANULADO, Rol.MESERO));
        assertEquals(409, e.getEstadoHttp());
        assertTrue(e.getMessage().contains("PENDIENTE"));
    }

    @Test
    @DisplayName("PU-61 [RF-25/RF-02] cocina y caja no pueden anular (403)")
    void anularConRolIncorrecto() {
        for (Rol rol : new Rol[] {Rol.COCINA, Rol.CAJERO, Rol.ADMIN}) {
            assertEquals(403, assertThrows(ReglaNegocioException.class,
                    () -> MaquinaEstados.validarTransicion(PENDIENTE, ANULADO, rol)).getEstadoHttp());
        }
    }

    @Test
    @DisplayName("PU-62 [RF-25] un pedido anulado no admite ningun cambio posterior")
    void anuladoEsFinal() {
        assertThrows(ReglaNegocioException.class, () -> MaquinaEstados.validarTransicion(ANULADO, EN_PREPARACION, Rol.COCINA));
        assertThrows(ReglaNegocioException.class, () -> MaquinaEstados.validarTransicion(ANULADO, ANULADO, Rol.MESERO));
    }
}
