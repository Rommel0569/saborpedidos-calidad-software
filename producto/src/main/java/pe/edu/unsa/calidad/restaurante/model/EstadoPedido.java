package pe.edu.unsa.calidad.restaurante.model;

/** Estados del pedido segun regla de negocio 6 (orden estricto). */
public enum EstadoPedido {
    PENDIENTE("Pendiente"), EN_PREPARACION("En preparación"), LISTO("Listo"),
    ENTREGADO("Entregado"), CERRADO("Pagado y cerrado"),
    /** CC-01 (RF-25): pedido anulado por el mesero antes de que cocina lo inicie. */
    ANULADO("Anulado");

    /** Pedidos que mantienen ocupada su mesa: todavía no se cobraron ni se anularon. */
    public static final java.util.List<EstadoPedido> ABIERTOS =
            java.util.List.of(PENDIENTE, EN_PREPARACION, LISTO, ENTREGADO);

    private final String etiqueta;

    EstadoPedido(String etiqueta) { this.etiqueta = etiqueta; }

    public String getEtiqueta() { return etiqueta; }
}
