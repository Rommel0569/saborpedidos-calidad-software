package pe.edu.unsa.calidad.restaurante.domain;

import pe.edu.unsa.calidad.restaurante.model.EstadoPedido;
import pe.edu.unsa.calidad.restaurante.model.Rol;

/**
<<<<<<< .working
 * RF-12..RF-15 y RF-25 (CC-01): flujo PENDIENTE -> EN_PREPARACION -> LISTO -> ENTREGADO -> CERRADO, o PENDIENTE -> ANULADO.
||||||| .merge-left.r11
 * RF-12, RF-13, RF-14, RF-15: flujo PENDIENTE -> EN_PREPARACION -> LISTO -> ENTREGADO -> CERRADO.
=======
 * RF-12, RF-13, RF-14, RF-15 y RF-19 (cada transicion queda en el historial): flujo PENDIENTE -> EN_PREPARACION -> LISTO -> ENTREGADO -> CERRADO.
>>>>>>> .merge-right.r19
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
            case CERRADO, ANULADO -> null;
        };
    }

    /** Rol autorizado para ejecutar la transicion hacia el estado indicado (regla 7). */
    public static Rol rolResponsable(EstadoPedido destino) {
        return switch (destino) {
            case EN_PREPARACION, LISTO -> Rol.COCINA;
            case ENTREGADO, ANULADO -> Rol.MESERO;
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
        if (actual == EstadoPedido.CERRADO || actual == EstadoPedido.ANULADO) {
            throw ReglaNegocioException.conflicto("El pedido esta cerrado o anulado y no admite cambios");
        }
        if (destino == EstadoPedido.CERRADO) {
            throw ReglaNegocioException.conflicto("El cierre solo se produce al registrar el cobro");
        }
        // CC-01: la anulacion solo es posible mientras cocina no haya iniciado la preparacion.
        if (destino == EstadoPedido.ANULADO) {
            if (actual != EstadoPedido.PENDIENTE) {
                throw ReglaNegocioException.conflicto(
                        "Solo se puede anular un pedido PENDIENTE (estado actual: " + actual + ")");
            }
        } else if (siguiente(actual) != destino) {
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
