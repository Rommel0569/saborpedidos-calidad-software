package pe.edu.unsa.calidad.restaurante.service;

import java.util.List;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import pe.edu.unsa.calidad.restaurante.model.EventoAuditoria;
import pe.edu.unsa.calidad.restaurante.repository.EventoAuditoriaRepository;

/** RF-24 / RNF-13: registro de eventos criticos con actor, accion, fecha y resultado. */
@Service
public class AuditoriaService {

    private final EventoAuditoriaRepository repo;

    public AuditoriaService(EventoAuditoriaRepository repo) { this.repo = repo; }

    @Transactional
    public void registrar(String usuario, String accion, String entidad, Long entidadId, String resultado) {
        repo.save(new EventoAuditoria(usuario, accion, entidad, entidadId, resultado));
    }

    @Transactional(readOnly = true)
    public List<EventoAuditoria> ultimos() { return repo.findTop50ByOrderByIdDesc(); }
}
