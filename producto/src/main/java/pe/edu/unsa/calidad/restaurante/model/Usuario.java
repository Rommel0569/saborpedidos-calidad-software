package pe.edu.unsa.calidad.restaurante.model;

import jakarta.persistence.*;

@Entity
@Table(name = "usuarios")
public class Usuario {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    @Column(nullable = false, unique = true, length = 40)
    private String username;
    /** Hash BCrypt (RNF-14): nunca texto plano. */
    @Column(nullable = false)
    private String passwordHash;
    @Column(nullable = false, length = 80)
    private String nombre;
    @Enumerated(EnumType.STRING) @Column(nullable = false, length = 20)
    private Rol rol;
    @Column(nullable = false)
    private boolean activo = true;

    protected Usuario() { }

    public Usuario(String username, String passwordHash, String nombre, Rol rol) {
        this.username = username; this.passwordHash = passwordHash; this.nombre = nombre; this.rol = rol;
    }

    public Long getId() { return id; }
    public String getUsername() { return username; }
    public String getPasswordHash() { return passwordHash; }
    public String getNombre() { return nombre; }
    public Rol getRol() { return rol; }
    public void setRol(Rol rol) { this.rol = rol; }
    public boolean isActivo() { return activo; }
    public void setActivo(boolean activo) { this.activo = activo; }
}
