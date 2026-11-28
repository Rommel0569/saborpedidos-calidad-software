package pe.edu.unsa.calidad.restaurante.service;

import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.List;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import pe.edu.unsa.calidad.restaurante.domain.CalculadoraImportes;
import pe.edu.unsa.calidad.restaurante.domain.ReglaNegocioException;
import pe.edu.unsa.calidad.restaurante.domain.ValidadorPago;
import pe.edu.unsa.calidad.restaurante.model.*;
import pe.edu.unsa.calidad.restaurante.repository.*;

/** Proceso P03: cobro, cierre de pedidos y liberación de mesa en una única transacción (RF-16, RF-17). */
@Service
public class PagoService {

    /** Resultado de cobrar toda la cuenta de una mesa. */
    public record Cuenta(BigDecimal total, BigDecimal cambio, List<Pago> pagos) { }

    private final PedidoRepository pedidos;
    private final PagoRepository pagos;
    private final MesaRepository mesas;
    private final HistorialEstadoRepository historial;
    private final AuditoriaService auditoria;

    public PagoService(PedidoRepository pedidos, PagoRepository pagos, MesaRepository mesas,
                       HistorialEstadoRepository historial, AuditoriaService auditoria) {
        this.pedidos = pedidos;
        this.pagos = pagos;
        this.mesas = mesas;
        this.historial = historial;
        this.auditoria = auditoria;
    }

    @Transactional
    public Pago cobrar(Long pedidoId, BigDecimal montoRecibido, Usuario cajero) {
        return cobrar(pedidoId, montoRecibido, cajero, FormaPago.EFECTIVO, null);
    }

    /** Cobra un solo pedido. La mesa se libera si no le queda otro abierto. */
    @Transactional
    public Pago cobrar(Long pedidoId, BigDecimal montoRecibido, Usuario cajero, FormaPago forma, String referencia) {
        exigirCajero(cajero);
        Pedido pedido = pedidos.findById(pedidoId).orElse(null);
        ValidadorPago.validar(pedido, montoRecibido);
        String anotada = referenciaValida(forma, referencia, montoRecibido, pedido.getTotal());
        Mesa mesa = pedido.getMesa();
        mesas.buscarParaActualizar(mesa.getId());       // evita que se agregue un pedido mientras se libera
        BigDecimal cambio = CalculadoraImportes.cambio(montoRecibido, pedido.getTotal());
        Pago pago = registrar(pedido, pedidoId, cajero, montoRecibido, cambio, forma, anotada);
        if (!pedidos.existsByMesaIdAndEstadoInAndIdNot(mesa.getId(), EstadoPedido.ABIERTOS, pedidoId)) {
            liberar(mesa);
        }
        return pago;
    }

    /** Cobra de una vez todos los pedidos de la mesa. Exige que ya estén todos entregados. */
    @Transactional
    public Cuenta cobrarMesa(Long mesaId, BigDecimal montoRecibido, Usuario cajero, FormaPago forma, String referencia) {
        exigirCajero(cajero);
        Mesa mesa = mesas.buscarParaActualizar(mesaId)
                .orElseThrow(() -> ReglaNegocioException.noEncontrada("La mesa no existe"));
        List<Pedido> abiertos = pedidos.findByMesaIdAndEstadoInOrderByIdAsc(mesaId, EstadoPedido.ABIERTOS);
        if (abiertos.isEmpty()) {
            throw ReglaNegocioException.conflicto("La mesa no tiene pedidos por cobrar");
        }
        if (abiertos.stream().anyMatch(p -> p.getEstado() != EstadoPedido.ENTREGADO)) {
            throw ReglaNegocioException.conflicto("La mesa tiene pedidos sin entregar");
        }
        BigDecimal total = abiertos.stream().map(Pedido::getTotal).reduce(BigDecimal.ZERO, BigDecimal::add);
        ValidadorPago.validarMonto(montoRecibido, total);
        String anotada = referenciaValida(forma, referencia, montoRecibido, total);
        BigDecimal cambio = CalculadoraImportes.cambio(montoRecibido, total);

        // un pago por pedido; lo que sobra del billete queda anotado en el último
        List<Pago> registrados = new ArrayList<>();
        BigDecimal restante = montoRecibido;
        for (int i = 0; i < abiertos.size(); i++) {
            Pedido p = abiertos.get(i);
            boolean ultimo = i == abiertos.size() - 1;
            BigDecimal recibido = ultimo ? restante : p.getTotal();
            registrados.add(registrar(p, p.getId(), cajero, recibido, ultimo ? cambio : BigDecimal.ZERO.setScale(2),
                    forma, anotada));
            restante = restante.subtract(p.getTotal());
        }
        liberar(mesa);
        return new Cuenta(total, cambio, registrados);
    }

    private static void exigirCajero(Usuario cajero) {
        if (cajero.getRol() != Rol.CAJERO) {
            throw ReglaNegocioException.prohibida("Solo caja puede registrar pagos");
        }
    }

    private String referenciaValida(FormaPago forma, String referencia, BigDecimal monto, BigDecimal total) {
        String limpia = ValidadorPago.validarForma(forma, referencia, monto, total);
        if (limpia != null && pagos.existsByReferencia(limpia)) {
            throw ReglaNegocioException.conflicto("Ese número de operación ya fue registrado");
        }
        return limpia;
    }

    private Pago registrar(Pedido pedido, Long pedidoId, Usuario cajero, BigDecimal recibido, BigDecimal cambio,
                           FormaPago forma, String referencia) {
        FormaPago usada = forma == null ? FormaPago.EFECTIVO : forma;
        Pago pago = pagos.save(new Pago(pedido, cajero, recibido, pedido.getTotal(), cambio, usada, referencia));
        pedido.setEstado(EstadoPedido.CERRADO);
        pedidos.save(pedido);
        historial.save(new HistorialEstado(pedidoId, EstadoPedido.ENTREGADO, EstadoPedido.CERRADO, cajero.getUsername()));
        auditoria.registrar(cajero.getUsername(), "PAGO_REGISTRADO", "Pedido", pedidoId,
                "OK " + usada.getEtiqueta() + " monto=" + recibido);
        return pago;
    }

    private void liberar(Mesa mesa) {
        mesa.setEstado(EstadoMesa.LIBRE);
        mesas.save(mesa);
    }
}
