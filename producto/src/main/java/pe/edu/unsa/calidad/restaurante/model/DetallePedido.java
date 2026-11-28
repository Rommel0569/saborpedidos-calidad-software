package pe.edu.unsa.calidad.restaurante.model;

import jakarta.persistence.*;
import java.math.BigDecimal;

@Entity
@Table(name = "detalles_pedido")
public class DetallePedido {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    @ManyToOne(optional = false)
    private Pedido pedido;
    @ManyToOne(optional = false, fetch = FetchType.EAGER)
    private Producto producto;
    @Column(nullable = false)
    private int cantidad;
    /** Precio historico capturado al registrar (regla 10). */
    @Column(nullable = false, precision = 10, scale = 2)
    private BigDecimal precioUnitario;

    /** Indicación del cliente para cocina, por ejemplo "sin ají". */
    @Column(length = 120)
    private String nota;

    protected DetallePedido() { }

    public DetallePedido(Producto producto, int cantidad, BigDecimal precioUnitario) {
        this.producto = producto; this.cantidad = cantidad; this.precioUnitario = precioUnitario;
    }

    public DetallePedido(Producto producto, int cantidad, BigDecimal precioUnitario, String nota) {
        this(producto, cantidad, precioUnitario);
        this.nota = nota;
    }

    void setPedido(Pedido pedido) { this.pedido = pedido; }

    public Long getId() { return id; }
    public Producto getProducto() { return producto; }
    public int getCantidad() { return cantidad; }
    public BigDecimal getPrecioUnitario() { return precioUnitario; }
    public String getNota() { return nota; }
    public BigDecimal getSubtotal() { return precioUnitario.multiply(BigDecimal.valueOf(cantidad)); }
}
