package pe.edu.unsa.calidad.restaurante.repository;

import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import pe.edu.unsa.calidad.restaurante.model.HistorialEstado;

public interface HistorialEstadoRepository extends JpaRepository<HistorialEstado, Long> {
    List<HistorialEstado> findByPedidoIdOrderByIdAsc(Long pedidoId);
}
