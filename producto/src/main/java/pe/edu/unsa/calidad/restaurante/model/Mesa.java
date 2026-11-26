package pe.edu.unsa.calidad.restaurante.model;

import jakarta.persistence.*;

@Entity
@Table(name = "mesas")
public class Mesa {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    @Column(nullable = false, unique = true)
    private int numero;
    @Enumerated(EnumType.STRING) @Column(nullable = false, length = 10)
    private EstadoMesa estado = EstadoMesa.LIBRE;

    protected Mesa() { }

    public Mesa(int numero) { this.numero = numero; }

    public Long getId() { return id; }
    public int getNumero() { return numero; }
    public EstadoMesa getEstado() { return estado; }
    public void setEstado(EstadoMesa estado) { this.estado = estado; }
}
