package pe.edu.unsa.calidad.restaurante.service;

import java.math.BigDecimal;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import pe.edu.unsa.calidad.restaurante.domain.CalculadoraImportes;
import pe.edu.unsa.calidad.restaurante.domain.ReglaNegocioException;
import pe.edu.unsa.calidad.restaurante.domain.ValidadorPago;
import pe.edu.unsa.calidad.restaurante.model.*;
import pe.edu.unsa.calidad.restaurante.repository.*;

/** Proceso P03: cobro, cierre del pedido y liberacion de mesa en una unica transaccion (RF-16, RF-17). */
@Service
public class PagoService {

    private final PedidoRepository pedidos;
    private final PagoRepository pagos;
    private final MesaRepository mesas;
    private final HistorialEstadoRepository historial;
    private final AuditoriaService auditoria;

    public PagoService(PedidoRepository pedidos, PagoRepository pagos, MesaRepository mesas,
                       HistorialEstadoRepository historial, AuditoriaService auditoria) {
        this.pedidos = pedidos; this.pagos = pagos; this.mesas = mesas;
        this.historial = historial; this.auditoria = auditoria;
    }

    @Transactional
    public Pago cobrar(Long pedidoId, BigDecimal montoRecibido, Usuario cajero) {
        if (cajero.getRol() != Rol.CAJERO) {
            throw ReglaNegocioException.prohibida("Solo caja puede registrar pagos");
        }
        Pedido pedido = pedidos.findById(pedidoId).orElse(null);
        ValidadorPago.validar(pedido, montoRecibido);

        BigDecimal cambio = CalculadoraImportes.cambio(montoRecibido, pedido.getTotal());
        Pago pago = pagos.save(new Pago(pedido, cajero, montoRecibido, pedido.getTotal(), cambio));
        pedido.setEstado(EstadoPedido.CERRADO);
        pedidos.save(pedido);
        Mesa mesa = pedido.getMesa();
        mesa.setEstado(EstadoMesa.LIBRE);
        mesas.save(mesa);
        historial.save(new HistorialEstado(pedidoId, EstadoPedido.ENTREGADO, EstadoPedido.CERRADO, cajero.getUsername()));
        auditoria.registrar(cajero.getUsername(), "PAGO_REGISTRADO", "Pedido", pedidoId, "OK monto=" + montoRecibido);
        return pago;
    }
}
