package pe.edu.unsa.calidad.restaurante.model;

import jakarta.persistence.*;
import java.math.BigDecimal;

@Entity
@Table(name = "productos")
public class Producto {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    @Column(nullable = false, length = 80)
    private String nombre;
    @Column(nullable = false, precision = 10, scale = 2)
    private BigDecimal precio;
    @Column(nullable = false, length = 40)
    private String categoria;
    @Column(nullable = false)
    private boolean activo = true;

    /** Se acabó por hoy: se muestra en la carta pero no se puede pedir. Lo marca cocina. */
    @Column(nullable = false)
    private boolean agotado;

    protected Producto() { }

    public Producto(String nombre, BigDecimal precio, String categoria) {
        this.nombre = nombre; this.precio = precio; this.categoria = categoria;
    }

    public Long getId() { return id; }
    public String getNombre() { return nombre; }
    public void setNombre(String nombre) { this.nombre = nombre; }
    public BigDecimal getPrecio() { return precio; }
    public void setPrecio(BigDecimal precio) { this.precio = precio; }
    public String getCategoria() { return categoria; }
    public void setCategoria(String categoria) { this.categoria = categoria; }
    public boolean isAgotado() { return agotado; }
    public void setAgotado(boolean agotado) { this.agotado = agotado; }
    public boolean isActivo() { return activo; }
    public void setActivo(boolean activo) { this.activo = activo; }
}
