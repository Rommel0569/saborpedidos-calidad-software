package pe.edu.unsa.calidad.restaurante.service;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.*;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import pe.edu.unsa.calidad.restaurante.domain.ReglaNegocioException;
import pe.edu.unsa.calidad.restaurante.model.DetallePedido;
import pe.edu.unsa.calidad.restaurante.model.FormaPago;
import pe.edu.unsa.calidad.restaurante.model.Pago;
import pe.edu.unsa.calidad.restaurante.repository.PagoRepository;

/** RF-18: reporte de ventas cobradas por intervalo de fechas, por forma de pago y por plato. */
@Service
public class ReporteService {

    static final int PLATOS_EN_EL_RANKING = 5;

    public record TotalPorForma(FormaPago forma, int cobros, BigDecimal total) { }

    public record PlatoVendido(String nombre, int cantidad, BigDecimal importe) { }

    public record ReporteVentas(LocalDate desde, LocalDate hasta, int cantidadPedidos, BigDecimal totalVentas,
                                List<Pago> pagos, List<TotalPorForma> porForma, List<PlatoVendido> masVendidos) { }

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
        return new ReporteVentas(desde, hasta, lista.size(), suma(lista), lista, porForma(lista), masVendidos(lista));
    }

    private static BigDecimal suma(List<Pago> lista) {
        return lista.stream().map(Pago::getTotal).reduce(BigDecimal.ZERO, BigDecimal::add);
    }

    private static List<TotalPorForma> porForma(List<Pago> lista) {
        return Arrays.stream(FormaPago.values())
                .map(f -> {
                    List<Pago> deEsaForma = lista.stream().filter(p -> p.getFormaPago() == f).toList();
                    return new TotalPorForma(f, deEsaForma.size(), suma(deEsaForma));
                })
                .filter(t -> t.cobros() > 0)
                .toList();
    }

    private static List<PlatoVendido> masVendidos(List<Pago> lista) {
        Map<String, PlatoVendido> platos = new TreeMap<>();
        for (Pago pago : lista) {
            for (DetallePedido d : pago.getPedido().getDetalles()) {
                platos.merge(d.getProducto().getNombre(),
                        new PlatoVendido(d.getProducto().getNombre(), d.getCantidad(), d.getSubtotal()),
                        (a, b) -> new PlatoVendido(a.nombre(), a.cantidad() + b.cantidad(), a.importe().add(b.importe())));
            }
        }
        return platos.values().stream()
                .sorted(Comparator.comparingInt(PlatoVendido::cantidad).reversed())
                .limit(PLATOS_EN_EL_RANKING)
                .toList();
    }
}
