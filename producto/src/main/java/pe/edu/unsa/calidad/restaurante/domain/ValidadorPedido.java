package pe.edu.unsa.calidad.restaurante.domain;

import pe.edu.unsa.calidad.restaurante.model.EstadoMesa;
import pe.edu.unsa.calidad.restaurante.model.Mesa;
import pe.edu.unsa.calidad.restaurante.model.Producto;

/** RF-08, RF-09 y reglas 2, 3 y 5: validaciones previas al registro de un pedido. */
public final class ValidadorPedido {

    /** Maximo de unidades por item (regla 3). */
    public static final int CANTIDAD_MAXIMA = 50;

    private ValidadorPedido() { }

    public static void validarCantidad(int cantidad) {
        if (cantidad <= 0) {
            throw ReglaNegocioException.invalida("La cantidad debe ser un entero estrictamente positivo");
        }
        if (cantidad > CANTIDAD_MAXIMA) {
            throw ReglaNegocioException.invalida("La cantidad máxima por producto es " + CANTIDAD_MAXIMA);
        }
    }

    public static void validarProducto(Producto producto) {
        if (producto == null) {
            throw ReglaNegocioException.noEncontrada("El producto no existe");
        }
        if (!producto.isActivo()) {
            throw ReglaNegocioException.invalida("El producto '" + producto.getNombre() + "' está inactivo");
        }
    }

    public static void validarMesaDisponible(Mesa mesa) {
        if (mesa == null) {
            throw ReglaNegocioException.noEncontrada("La mesa no existe");
        }
        if (mesa.getEstado() != EstadoMesa.LIBRE) {
            throw ReglaNegocioException.conflicto("La mesa " + mesa.getNumero() + " ya tiene un pedido abierto");
        }
    }

    public static void validarHayItems(int cantidadItems) {
        if (cantidadItems <= 0) {
            throw ReglaNegocioException.invalida("El pedido debe contener al menos un producto");
        }
    }
}
