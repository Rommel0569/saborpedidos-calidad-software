package pe.edu.unsa.calidad.restaurante.domain;

import pe.edu.unsa.calidad.restaurante.model.EstadoPedido;
import pe.edu.unsa.calidad.restaurante.model.Rol;

/**
 * RF-12, RF-13, RF-14, RF-15: flujo PENDIENTE -> EN_PREPARACION -> LISTO -> ENTREGADO -> CERRADO.
 * Reglas 6, 7, 8 y 9. El cierre solo lo produce el cobro (servicio de pagos), no el endpoint de estado.
 */
public final class MaquinaEstados {

    private MaquinaEstados() { }

    /** Siguiente estado en el orden estricto; CERRADO no tiene siguiente. */
    public static EstadoPedido siguiente(EstadoPedido actual) {
        return switch (actual) {
            case PENDIENTE -> EstadoPedido.EN_PREPARACION;
            case EN_PREPARACION -> EstadoPedido.LISTO;
            case LISTO -> EstadoPedido.ENTREGADO;
            case ENTREGADO -> EstadoPedido.CERRADO;
            case CERRADO -> null;
        };
    }

    /** Rol autorizado para ejecutar la transicion hacia el estado indicado (regla 7). */
    public static Rol rolResponsable(EstadoPedido destino) {
        return switch (destino) {
            case EN_PREPARACION, LISTO -> Rol.COCINA;
            case ENTREGADO -> Rol.MESERO;
            case CERRADO -> Rol.CAJERO;
            case PENDIENTE -> null;
        };
    }

    /**
     * Valida una transicion solicitada por un usuario via cambio de estado.
     *
     * @throws ReglaNegocioException 409 si no respeta el flujo, 403 si el rol no corresponde
     */
    public static void validarTransicion(EstadoPedido actual, EstadoPedido destino, Rol rol) {
        if (actual == null || destino == null || rol == null) {
            throw ReglaNegocioException.invalida("Estado o rol no informado");
        }
        if (actual == EstadoPedido.CERRADO) {
            throw ReglaNegocioException.conflicto("El pedido esta cerrado y no admite cambios");
        }
        if (destino == EstadoPedido.CERRADO) {
            throw ReglaNegocioException.conflicto("El cierre solo se produce al registrar el cobro");
        }
        if (siguiente(actual) != destino) {
            throw ReglaNegocioException.conflicto(
                    "Transicion no permitida: " + actual + " -> " + destino
                            + " (el siguiente estado valido es " + siguiente(actual) + ")");
        }
        if (rolResponsable(destino) != rol) {
            throw ReglaNegocioException.prohibida(
                    "El rol " + rol + " no puede registrar el estado " + destino);
        }
    }
}
