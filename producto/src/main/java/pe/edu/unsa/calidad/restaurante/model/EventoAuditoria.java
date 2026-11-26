package pe.edu.unsa.calidad.restaurante.model;

import jakarta.persistence.*;
import java.time.LocalDateTime;

/** Evento de auditoria (regla 12, RNF-13). Nunca contiene contrasenas. */
@Entity
@Table(name = "eventos_auditoria")
public class EventoAuditoria {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    @Column(nullable = false, length = 40)
    private String usuario;
    @Column(nullable = false, length = 60)
    private String accion;
    @Column(length = 60)
    private String entidad;
    private Long entidadId;
    @Column(nullable = false, length = 200)
    private String resultado;
    @Column(nullable = false)
    private LocalDateTime fecha = LocalDateTime.now();

    protected EventoAuditoria() { }

    public EventoAuditoria(String usuario, String accion, String entidad, Long entidadId, String resultado) {
        this.usuario = usuario; this.accion = accion; this.entidad = entidad;
        this.entidadId = entidadId; this.resultado = resultado;
    }

    public Long getId() { return id; }
    public String getUsuario() { return usuario; }
    public String getAccion() { return accion; }
    public String getEntidad() { return entidad; }
    public Long getEntidadId() { return entidadId; }
    public String getResultado() { return resultado; }
    public LocalDateTime getFecha() { return fecha; }
}
