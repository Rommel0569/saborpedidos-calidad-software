package pe.edu.unsa.calidad.restaurante.repository;

import java.util.List;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;
import pe.edu.unsa.calidad.restaurante.model.Rol;
import pe.edu.unsa.calidad.restaurante.model.Usuario;

public interface UsuarioRepository extends JpaRepository<Usuario, Long> {
    Optional<Usuario> findByUsername(String username);

    List<Usuario> findAllByOrderByIdAsc();

    long countByRolAndActivoTrue(Rol rol);
}
