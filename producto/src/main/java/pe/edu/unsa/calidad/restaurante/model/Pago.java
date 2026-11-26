package pe.edu.unsa.calidad.restaurante.model;

import jakarta.persistence.*;
import java.math.BigDecimal;
import java.time.LocalDateTime;

@Entity
@Table(name = "pagos")
public class Pago {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    /** Unico: un solo pago por pedido (regla 9, RF-16). */
    @OneToOne(optional = false) @JoinColumn(unique = true)
    private Pedido pedido;
    @ManyToOne(optional = false)
    private Usuario cajero;
    @Column(nullable = false, precision = 12, scale = 2)
    private BigDecimal montoRecibido;
    @Column(nullable = false, precision = 12, scale = 2)
    private BigDecimal total;
    @Column(nullable = false, precision = 12, scale = 2)
    private BigDecimal cambio;
    @Column(nullable = false)
    private LocalDateTime fecha = LocalDateTime.now();

    protected Pago() { }

    public Pago(Pedido pedido, Usuario cajero, BigDecimal montoRecibido, BigDecimal total, BigDecimal cambio) {
        this.pedido = pedido; this.cajero = cajero; this.montoRecibido = montoRecibido;
        this.total = total; this.cambio = cambio;
    }

    public Long getId() { return id; }
    public Pedido getPedido() { return pedido; }
    public Usuario getCajero() { return cajero; }
    public BigDecimal getMontoRecibido() { return montoRecibido; }
    public BigDecimal getTotal() { return total; }
    public BigDecimal getCambio() { return cambio; }
    public LocalDateTime getFecha() { return fecha; }
}
