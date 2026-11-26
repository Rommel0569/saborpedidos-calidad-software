package pe.edu.unsa.calidad.restaurante.domain;

import static org.junit.jupiter.api.Assertions.*;

import java.math.BigDecimal;
import java.util.List;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import pe.edu.unsa.calidad.restaurante.model.DetallePedido;
import pe.edu.unsa.calidad.restaurante.model.Producto;

/** Componente 1: calculo de importes. Requisitos RF-10, RNF-09. Riesgo R-05 (error de importes). */
class CalculadoraImportesTest {

    private static DetallePedido linea(String precio, int cantidad) {
        return new DetallePedido(new Producto("P", new BigDecimal(precio), "C"), cantidad, new BigDecimal(precio));
    }

    @Test
    @DisplayName("PU-01 [RF-10] subtotal valido: 28.90 x 2 = 57.80")
    void subtotalValido() {
        assertEquals(new BigDecimal("57.80"), CalculadoraImportes.subtotal(new BigDecimal("28.90"), 2));
    }

    @Test
    @DisplayName("PU-02 [RNF-09] sin error de punto flotante: 0.10 x 3 = 0.30 exacto")
    void precisionDecimal() {
        assertEquals(new BigDecimal("0.30"), CalculadoraImportes.subtotal(new BigDecimal("0.10"), 3));
        // Con double, 0.1 * 3 produce 0.30000000000000004: se demuestra que no se usa.
        assertNotEquals(0.3d, 0.1d * 3);
    }

    @Test
    @DisplayName("PU-03 [RF-10] limite: cantidad 1 devuelve el precio unitario")
    void limiteCantidadUno() {
        assertEquals(new BigDecimal("5.00"), CalculadoraImportes.subtotal(new BigDecimal("5"), 1));
    }

    @Test
    @DisplayName("PU-04 [RF-10] cantidad cero o negativa lanza excepcion 400")
    void cantidadInvalida() {
        ReglaNegocioException e0 = assertThrows(ReglaNegocioException.class,
                () -> CalculadoraImportes.subtotal(new BigDecimal("5.00"), 0));
        ReglaNegocioException eN = assertThrows(ReglaNegocioException.class,
                () -> CalculadoraImportes.subtotal(new BigDecimal("5.00"), -3));
        assertEquals(400, e0.getEstadoHttp());
        assertEquals(400, eN.getEstadoHttp());
    }

    @Test
    @DisplayName("PU-05 [RF-10] precio nulo o negativo lanza excepcion")
    void precioInvalido() {
        assertThrows(ReglaNegocioException.class, () -> CalculadoraImportes.subtotal(null, 1));
        assertThrows(ReglaNegocioException.class, () -> CalculadoraImportes.subtotal(new BigDecimal("-1"), 1));
    }

    @Test
    @DisplayName("PU-06 [RF-10] total de varias lineas: 2x28.90 + 1x5.00 = 62.80")
    void totalVariasLineas() {
        assertEquals(new BigDecimal("62.80"),
                CalculadoraImportes.total(List.of(linea("28.90", 2), linea("5.00", 1))));
    }

    @Test
    @DisplayName("PU-07 [RF-10] total de lista vacia o nula lanza excepcion")
    void totalVacio() {
        assertThrows(ReglaNegocioException.class, () -> CalculadoraImportes.total(List.of()));
        assertThrows(ReglaNegocioException.class, () -> CalculadoraImportes.total(null));
    }

    @Test
    @DisplayName("PU-08 [RF-16] cambio = recibido - total con dos decimales")
    void cambio() {
        assertEquals(new BigDecimal("37.20"), CalculadoraImportes.cambio(new BigDecimal("100"), new BigDecimal("62.80")));
        assertEquals(new BigDecimal("0.00"), CalculadoraImportes.cambio(new BigDecimal("62.80"), new BigDecimal("62.80")));
    }
}
