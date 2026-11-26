package pe.edu.unsa.calidad.restaurante.service;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import pe.edu.unsa.calidad.restaurante.domain.CalculadoraImportes;
import pe.edu.unsa.calidad.restaurante.domain.MaquinaEstados;
import pe.edu.unsa.calidad.restaurante.domain.ReglaNegocioException;
import pe.edu.unsa.calidad.restaurante.domain.ValidadorPedido;
import pe.edu.unsa.calidad.restaurante.model.*;
import pe.edu.unsa.calidad.restaurante.repository.*;

/** Procesos P01 (registro) y P02 (preparacion y entrega). */
@Service
public class PedidoService {

    public record ItemSolicitud(Long productoId, int cantidad) { }

    private final PedidoRepository pedidos;
    private final MesaRepository mesas;
    private final ProductoRepository productos;
    private final HistorialEstadoRepository historial;
    private final AuditoriaService auditoria;

    public PedidoService(PedidoRepository pedidos, MesaRepository mesas, ProductoRepository productos,
                         HistorialEstadoRepository historial, AuditoriaService auditoria) {
        this.pedidos = pedidos; this.mesas = mesas; this.productos = productos;
        this.historial = historial; this.auditoria = auditoria;
    }

    /** RF-08/09/10/21: registra cabecera y detalles de forma atomica. */
    @Transactional
    public Pedido crear(Long mesaId, List<ItemSolicitud> items, String claveOperacion, Usuario mesero) {
        if (claveOperacion != null && !claveOperacion.isBlank()) {
            Optional<Pedido> previo = pedidos.findByClaveOperacion(claveOperacion);
            if (previo.isPresent()) {
                return previo.get();
            }
        } else {
            claveOperacion = null;
        }
        ValidadorPedido.validarHayItems(items == null ? 0 : items.size());

        Map<Long, Integer> consolidado = new LinkedHashMap<>();
        for (ItemSolicitud it : items) {
            consolidado.merge(it.productoId(), it.cantidad(), Integer::sum);
        }

        Mesa mesa = mesas.buscarParaActualizar(mesaId).orElse(null);
        ValidadorPedido.validarMesaDisponible(mesa);

        Pedido pedido = new Pedido(mesa, mesero, claveOperacion);
        for (Map.Entry<Long, Integer> e : consolidado.entrySet()) {
            Producto p = e.getKey() == null ? null : productos.findById(e.getKey()).orElse(null);
            ValidadorPedido.validarProducto(p);
            ValidadorPedido.validarCantidad(e.getValue());
            pedido.agregarDetalle(new DetallePedido(p, e.getValue(), p.getPrecio()));
        }
        pedido.setTotal(CalculadoraImportes.total(pedido.getDetalles()));
        mesa.setEstado(EstadoMesa.OCUPADA);
        mesas.save(mesa);
        Pedido guardado = pedidos.save(pedido);
        historial.save(new HistorialEstado(guardado.getId(), null, EstadoPedido.PENDIENTE, mesero.getUsername()));
        auditoria.registrar(mesero.getUsername(), "PEDIDO_CREADO", "Pedido", guardado.getId(),
                "OK total=" + guardado.getTotal());
        return guardado;
    }

    /** RF-12/13/14/15/19: transicion de estado validada por la maquina de estados. */
    @Transactional
    public Pedido cambiarEstado(Long pedidoId, EstadoPedido destino, Usuario usuario) {
        Pedido pedido = obtener(pedidoId);
        MaquinaEstados.validarTransicion(pedido.getEstado(), destino, usuario.getRol());
        EstadoPedido anterior = pedido.getEstado();
        pedido.setEstado(destino);
        if (destino == EstadoPedido.ANULADO) {            // CC-01: la mesa vuelve a estar disponible
            Mesa mesa = pedido.getMesa();
            mesa.setEstado(EstadoMesa.LIBRE);
            mesas.save(mesa);
        }
        Pedido guardado = pedidos.save(pedido);
        historial.save(new HistorialEstado(pedidoId, anterior, destino, usuario.getUsername()));
        auditoria.registrar(usuario.getUsername(), "PEDIDO_ESTADO", "Pedido", pedidoId, anterior + "->" + destino);
        return guardado;
    }

    @Transactional(readOnly = true)
    public Pedido obtener(Long id) {
        return pedidos.findById(id)
                .orElseThrow(() -> ReglaNegocioException.noEncontrada("El pedido " + id + " no existe"));
    }

    /** RF-11: busqueda por estado y mesa. */
    @Transactional(readOnly = true)
    public List<Pedido> buscar(EstadoPedido estado, Long mesaId) { return pedidos.buscar(estado, mesaId); }

    @Transactional(readOnly = true)
    public List<Pedido> porEstados(List<EstadoPedido> estados) {
        return pedidos.findByEstadoInOrderByFechaCreacionAsc(estados);
    }

    @Transactional(readOnly = true)
    public List<HistorialEstado> historial(Long pedidoId) {
        return historial.findByPedidoIdOrderByIdAsc(pedidoId);
    }
}
