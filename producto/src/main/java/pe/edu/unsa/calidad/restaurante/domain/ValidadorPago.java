package pe.edu.unsa.calidad.restaurante.domain;

import java.math.BigDecimal;
import pe.edu.unsa.calidad.restaurante.model.EstadoPedido;
import pe.edu.unsa.calidad.restaurante.model.FormaPago;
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
        validarMonto(montoRecibido, pedido.getTotal());
    }

    public static void validarMonto(BigDecimal montoRecibido, BigDecimal total) {
        if (montoRecibido == null || montoRecibido.signum() <= 0) {
            throw ReglaNegocioException.invalida("El monto recibido debe ser mayor que cero");
        }
        if (montoRecibido.compareTo(total) < 0) {
            throw ReglaNegocioException.invalida("Monto insuficiente: el total es " + total);
        }
    }

    /**
     * Con Yape el abono es exacto y se anota el número de operación; en efectivo no se guarda referencia.
     *
     * @return la referencia que debe guardarse (null en efectivo)
     */
    public static String validarForma(FormaPago forma, String referencia, BigDecimal montoRecibido, BigDecimal total) {
        if (forma != FormaPago.YAPE) {
            return null;
        }
        String limpia = referencia == null ? "" : referencia.trim();
        if (!limpia.matches("\\d{6,12}")) {
            throw ReglaNegocioException.invalida("Ingrese el número de operación de Yape (6 a 12 dígitos)");
        }
        if (montoRecibido.compareTo(total) != 0) {
            throw ReglaNegocioException.invalida("Con Yape el monto debe ser igual al total: " + total);
        }
        return limpia;
    }
}
