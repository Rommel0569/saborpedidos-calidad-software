package pe.edu.unsa.calidad.restaurante.model;

import jakarta.persistence.*;
import java.time.LocalDateTime;

/** Historial de transiciones de estado (RF-19). */
@Entity
@Table(name = "historial_estados")
public class HistorialEstado {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    @Column(nullable = false)
    private Long pedidoId;
    @Enumerated(EnumType.STRING) @Column(length = 20)
    private EstadoPedido desde;
    @Enumerated(EnumType.STRING) @Column(nullable = false, length = 20)
    private EstadoPedido hasta;
    @Column(nullable = false, length = 40)
    private String usuario;
    @Column(nullable = false)
    private LocalDateTime fecha = LocalDateTime.now();

    protected HistorialEstado() { }

    public HistorialEstado(Long pedidoId, EstadoPedido desde, EstadoPedido hasta, String usuario) {
        this.pedidoId = pedidoId; this.desde = desde; this.hasta = hasta; this.usuario = usuario;
    }

    public Long getId() { return id; }
    public Long getPedidoId() { return pedidoId; }
    public EstadoPedido getDesde() { return desde; }
    public EstadoPedido getHasta() { return hasta; }
    public String getUsuario() { return usuario; }
    public LocalDateTime getFecha() { return fecha; }
}
