package pe.edu.unsa.calidad.restaurante.model;

import jakarta.persistence.*;
import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

@Entity
@Table(name = "pedidos")
public class Pedido {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    @ManyToOne(optional = false, fetch = FetchType.EAGER)
    private Mesa mesa;
    @ManyToOne(optional = false, fetch = FetchType.EAGER)
    private Usuario mesero;
    @Enumerated(EnumType.STRING) @Column(nullable = false, length = 20)
    private EstadoPedido estado = EstadoPedido.PENDIENTE;
    @Column(nullable = false, precision = 12, scale = 2)
    private BigDecimal total = BigDecimal.ZERO;
    @Column(nullable = false)
    private LocalDateTime fechaCreacion = LocalDateTime.now();
    /** Clave de idempotencia (RF-21). */
    @Column(unique = true, length = 64)
    private String claveOperacion;
    @Version
    private Long version;
    @OneToMany(mappedBy = "pedido", cascade = CascadeType.ALL, orphanRemoval = true, fetch = FetchType.EAGER)
    private List<DetallePedido> detalles = new ArrayList<>();

    protected Pedido() { }

    public Pedido(Mesa mesa, Usuario mesero, String claveOperacion) {
        this.mesa = mesa; this.mesero = mesero; this.claveOperacion = claveOperacion;
    }

    public void agregarDetalle(DetallePedido d) { d.setPedido(this); detalles.add(d); }

    public Long getId() { return id; }
    public Mesa getMesa() { return mesa; }
    public Usuario getMesero() { return mesero; }
    public EstadoPedido getEstado() { return estado; }
    public void setEstado(EstadoPedido estado) { this.estado = estado; }
    public BigDecimal getTotal() { return total; }
    public void setTotal(BigDecimal total) { this.total = total; }
    public LocalDateTime getFechaCreacion() { return fechaCreacion; }
    public String getClaveOperacion() { return claveOperacion; }
    public List<DetallePedido> getDetalles() { return detalles; }
}
