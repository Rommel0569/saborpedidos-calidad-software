package pe.edu.unsa.calidad.restaurante.repository;

import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import pe.edu.unsa.calidad.restaurante.model.EventoAuditoria;

public interface EventoAuditoriaRepository extends JpaRepository<EventoAuditoria, Long> {
    List<EventoAuditoria> findTop50ByOrderByIdDesc();
}
