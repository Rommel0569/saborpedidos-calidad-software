package pe.edu.unsa.calidad.restaurante.repository;

import jakarta.persistence.LockModeType;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Lock;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import pe.edu.unsa.calidad.restaurante.model.Mesa;

public interface MesaRepository extends JpaRepository<Mesa, Long> {

    /** Bloqueo pesimista: serializa la creacion concurrente de pedidos sobre una mesa (RNF-10). */
    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("select m from Mesa m where m.id = :id")
    Optional<Mesa> buscarParaActualizar(@Param("id") Long id);
}
