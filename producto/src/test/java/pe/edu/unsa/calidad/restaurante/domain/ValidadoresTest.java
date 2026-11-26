package pe.edu.unsa.calidad.restaurante.domain;

import static org.junit.jupiter.api.Assertions.*;

import java.math.BigDecimal;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import pe.edu.unsa.calidad.restaurante.model.*;

/** Componentes 3 y 4: validacion de pedidos y de pagos. Requisitos RF-08, RF-09, RF-16. */
class ValidadoresTest {

    private static Pedido pedidoEn(EstadoPedido estado, String total) {
        Pedido p = new Pedido(new Mesa(1), new Usuario("m", "h", "M", Rol.MESERO), null);
        p.setEstado(estado);
        p.setTotal(new BigDecimal(total));
        return p;
    }

    // ---- ValidadorPedido ----

    @ParameterizedTest(name = "PU-18 [RF-09] cantidad valida {0}")
    @ValueSource(ints = {1, 2, ValidadorPedido.CANTIDAD_MAXIMA})
    void cantidadValida(int c) {
        assertDoesNotThrow(() -> ValidadorPedido.validarCantidad(c));
    }

    @ParameterizedTest(name = "PU-19 [RF-09] cantidad invalida {0}")
    @ValueSource(ints = {0, -1, ValidadorPedido.CANTIDAD_MAXIMA + 1, 1000})
    void cantidadInvalida(int c) {
        assertEquals(400, assertThrows(ReglaNegocioException.class, () -> ValidadorPedido.validarCantidad(c)).getEstadoHttp());
    }

    @Test
    @DisplayName("PU-20 [RF-09] producto inactivo o inexistente es rechazado")
    void productoInvalido() {
        Producto inactivo = new Producto("Cuy", new BigDecimal("65"), "Fondos");
        inactivo.setActivo(false);
        assertEquals(400, assertThrows(ReglaNegocioException.class, () -> ValidadorPedido.validarProducto(inactivo)).getEstadoHttp());
        assertEquals(404, assertThrows(ReglaNegocioException.class, () -> ValidadorPedido.validarProducto(null)).getEstadoHttp());
        assertDoesNotThrow(() -> ValidadorPedido.validarProducto(new Producto("Ok", BigDecimal.ONE, "C")));
    }

    @Test
    @DisplayName("PU-21 [RF-08] mesa ocupada (409) o inexistente (404) es rechazada")
    void mesaNoDisponible() {
        Mesa ocupada = new Mesa(3);
        ocupada.setEstado(EstadoMesa.OCUPADA);
        assertEquals(409, assertThrows(ReglaNegocioException.class, () -> ValidadorPedido.validarMesaDisponible(ocupada)).getEstadoHttp());
        assertEquals(404, assertThrows(ReglaNegocioException.class, () -> ValidadorPedido.validarMesaDisponible(null)).getEstadoHttp());
        assertDoesNotThrow(() -> ValidadorPedido.validarMesaDisponible(new Mesa(4)));
    }

    @Test
    @DisplayName("PU-22 [RF-08] pedido sin items es rechazado")
    void sinItems() {
        assertThrows(ReglaNegocioException.class, () -> ValidadorPedido.validarHayItems(0));
        assertDoesNotThrow(() -> ValidadorPedido.validarHayItems(1));
    }

    // ---- ValidadorPago ----

    @Test
    @DisplayName("PU-23 [RF-16] pago valido: pedido entregado y monto igual al total (limite)")
    void pagoValido() {
        assertDoesNotThrow(() -> ValidadorPago.validar(pedidoEn(EstadoPedido.ENTREGADO, "62.80"), new BigDecimal("62.80")));
    }

    @Test
    @DisplayName("PU-24 [RF-16] monto insuficiente (62.79 < 62.80) es rechazado con 400")
    void montoInsuficiente() {
        assertEquals(400, assertThrows(ReglaNegocioException.class,
                () -> ValidadorPago.validar(pedidoEn(EstadoPedido.ENTREGADO, "62.80"), new BigDecimal("62.79"))).getEstadoHttp());
    }

    @Test
    @DisplayName("PU-25 [RF-16] monto nulo, cero o negativo es rechazado")
    void montoInvalido() {
        Pedido p = pedidoEn(EstadoPedido.ENTREGADO, "10.00");
        assertThrows(ReglaNegocioException.class, () -> ValidadorPago.validar(p, null));
        assertThrows(ReglaNegocioException.class, () -> ValidadorPago.validar(p, BigDecimal.ZERO));
        assertThrows(ReglaNegocioException.class, () -> ValidadorPago.validar(p, new BigDecimal("-5")));
    }

    @Test
    @DisplayName("PU-26 [RF-16/17] cobrar un pedido no entregado o ya cerrado es rechazado (409)")
    void estadoIncorrecto() {
        assertEquals(409, assertThrows(ReglaNegocioException.class,
                () -> ValidadorPago.validar(pedidoEn(EstadoPedido.LISTO, "10"), BigDecimal.TEN)).getEstadoHttp());
        assertEquals(409, assertThrows(ReglaNegocioException.class,
                () -> ValidadorPago.validar(pedidoEn(EstadoPedido.CERRADO, "10"), BigDecimal.TEN)).getEstadoHttp());
        assertEquals(404, assertThrows(ReglaNegocioException.class,
                () -> ValidadorPago.validar(null, BigDecimal.TEN)).getEstadoHttp());
    }
}
