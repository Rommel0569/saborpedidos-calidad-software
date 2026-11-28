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
        if (producto.isAgotado()) {
            throw ReglaNegocioException.invalida("El producto '" + producto.getNombre() + "' está agotado");
        }
    }

    /** Un pedido adicional solo tiene sentido en una mesa que ya tiene una cuenta abierta. */
    public static void validarMesaOcupada(Mesa mesa) {
        if (mesa == null) {
            throw ReglaNegocioException.noEncontrada("La mesa no existe");
        }
        if (mesa.getEstado() != EstadoMesa.OCUPADA) {
            throw ReglaNegocioException.conflicto(
                    "La mesa " + mesa.getNumero() + " está libre: registre un pedido nuevo");
        }
    }

    /** Devuelve la indicación sin espacios sobrantes, o null si viene vacía. */
    public static String normalizarNota(String nota) {
        if (nota == null || nota.isBlank()) {
            return null;
        }
        String limpia = nota.trim().replaceAll("\\s+", " ");
        if (limpia.length() > 120) {
            throw ReglaNegocioException.invalida("La indicación admite como máximo 120 caracteres");
        }
        return limpia;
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
