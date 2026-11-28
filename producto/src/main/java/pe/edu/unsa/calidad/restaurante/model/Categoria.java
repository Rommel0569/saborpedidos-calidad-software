package pe.edu.unsa.calidad.restaurante.model;

import jakarta.persistence.*;

/** Categoría del menú (RF-23). Los productos la referencian por nombre; el cambio de nombre se propaga. */
@Entity
@Table(name = "categorias")
public class Categoria {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    @Column(nullable = false, unique = true, length = 40)
    private String nombre;
    @Column(nullable = false)
    private boolean activa = true;

    protected Categoria() { }

    public Categoria(String nombre) { this.nombre = nombre; }

    public Long getId() { return id; }
    public String getNombre() { return nombre; }
    public void setNombre(String nombre) { this.nombre = nombre; }
    public boolean isActiva() { return activa; }
    public void setActiva(boolean activa) { this.activa = activa; }
}
