package pe.edu.unsa.calidad.restaurante.repository;

import java.time.LocalDateTime;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import pe.edu.unsa.calidad.restaurante.model.Pago;

public interface PagoRepository extends JpaRepository<Pago, Long> {
    List<Pago> findByFechaBetweenOrderByFechaAsc(LocalDateTime desde, LocalDateTime hasta);

    boolean existsByReferencia(String referencia);
}
