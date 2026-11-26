package pe.edu.unsa.calidad.restaurante.domain;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.List;
import pe.edu.unsa.calidad.restaurante.model.DetallePedido;

/** RF-10 / RNF-09: calculo de importes con aritmetica decimal exacta (nunca double). */
public final class CalculadoraImportes {

    private CalculadoraImportes() { }

    public static BigDecimal subtotal(BigDecimal precioUnitario, int cantidad) {
        if (precioUnitario == null || precioUnitario.signum() < 0) {
            throw ReglaNegocioException.invalida("El precio unitario debe ser mayor o igual a cero");
        }
        if (cantidad <= 0) {
            throw ReglaNegocioException.invalida("La cantidad debe ser un entero positivo");
        }
        return precioUnitario.multiply(BigDecimal.valueOf(cantidad)).setScale(2, RoundingMode.HALF_UP);
    }

    public static BigDecimal total(List<DetallePedido> detalles) {
        if (detalles == null || detalles.isEmpty()) {
            throw ReglaNegocioException.invalida("El pedido debe contener al menos un producto");
        }
        BigDecimal suma = BigDecimal.ZERO;
        for (DetallePedido d : detalles) {
            suma = suma.add(subtotal(d.getPrecioUnitario(), d.getCantidad()));
        }
        return suma.setScale(2, RoundingMode.HALF_UP);
    }

    public static BigDecimal cambio(BigDecimal recibido, BigDecimal total) {
        return recibido.subtract(total).setScale(2, RoundingMode.HALF_UP);
    }
}
