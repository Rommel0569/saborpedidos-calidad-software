package pe.edu.unsa.calidad.restaurante.domain;

import java.math.BigDecimal;
import pe.edu.unsa.calidad.restaurante.model.EstadoPedido;
import pe.edu.unsa.calidad.restaurante.model.Pedido;

/** RF-16 y reglas 8 y 9: condiciones para registrar un cobro. */
public final class ValidadorPago {

    private ValidadorPago() { }

    public static void validar(Pedido pedido, BigDecimal montoRecibido) {
        if (pedido == null) {
            throw ReglaNegocioException.noEncontrada("El pedido no existe");
        }
        if (pedido.getEstado() == EstadoPedido.CERRADO) {
            throw ReglaNegocioException.conflicto("El pedido ya fue cobrado y cerrado");
        }
        if (pedido.getEstado() != EstadoPedido.ENTREGADO) {
            throw ReglaNegocioException.conflicto("Solo se puede cobrar un pedido entregado");
        }
        if (montoRecibido == null || montoRecibido.signum() <= 0) {
            throw ReglaNegocioException.invalida("El monto recibido debe ser mayor que cero");
        }
        if (montoRecibido.compareTo(pedido.getTotal()) < 0) {
            throw ReglaNegocioException.invalida("Monto insuficiente: el total es " + pedido.getTotal());
        }
    }
}
