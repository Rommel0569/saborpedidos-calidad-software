package pe.edu.unsa.calidad.restaurante.service;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import pe.edu.unsa.calidad.restaurante.domain.ReglaNegocioException;
import pe.edu.unsa.calidad.restaurante.model.Pago;
import pe.edu.unsa.calidad.restaurante.repository.PagoRepository;

/** RF-18: reporte consolidado de ventas cerradas por intervalo de fechas. */
@Service
public class ReporteService {

    public record ReporteVentas(LocalDate desde, LocalDate hasta, int cantidadPedidos, BigDecimal totalVentas,
                                List<Pago> pagos) { }

    private final PagoRepository pagos;

    public ReporteService(PagoRepository pagos) { this.pagos = pagos; }

    @Transactional(readOnly = true)
    public ReporteVentas ventas(LocalDate desde, LocalDate hasta) {
        if (desde == null || hasta == null) {
            throw ReglaNegocioException.invalida("Debe indicar las fechas desde y hasta");
        }
        if (desde.isAfter(hasta)) {
            throw ReglaNegocioException.invalida("La fecha inicial no puede ser posterior a la final");
        }
        List<Pago> lista = pagos.findByFechaBetweenOrderByFechaAsc(desde.atStartOfDay(), hasta.plusDays(1).atStartOfDay());
        BigDecimal total = lista.stream().map(Pago::getTotal).reduce(BigDecimal.ZERO, BigDecimal::add);
        return new ReporteVentas(desde, hasta, lista.size(), total, lista);
    }
}
