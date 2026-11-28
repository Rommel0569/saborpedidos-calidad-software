package pe.edu.unsa.calidad.restaurante.service;

import java.util.HashMap;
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

    public record ItemSolicitud(Long productoId, int cantidad, String nota) {
        public ItemSolicitud(Long productoId, int cantidad) { this(productoId, cantidad, null); }
    }

    /** Las unidades de un plato con la misma indicación forman una sola línea. */
    private record Linea(Long productoId, String nota) { }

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
        return crear(mesaId, items, claveOperacion, mesero, false);
    }

    /**
     * @param adicional true para agregar a la cuenta de una mesa ocupada; false para abrir una mesa libre.
     *                  Se pide de forma explícita para que dos meseros no abran la misma mesa sin saberlo (RNF-10).
     */
    @Transactional
    public Pedido crear(Long mesaId, List<ItemSolicitud> items, String claveOperacion, Usuario mesero,
                        boolean adicional) {
        if (claveOperacion != null && !claveOperacion.isBlank()) {
            Optional<Pedido> previo = pedidos.findByClaveOperacion(claveOperacion);
            if (previo.isPresent()) {
                return previo.get();
            }
        } else {
            claveOperacion = null;
        }
        ValidadorPedido.validarHayItems(items == null ? 0 : items.size());

        Map<Linea, Integer> consolidado = new LinkedHashMap<>();
        for (ItemSolicitud it : items) {
            consolidado.merge(new Linea(it.productoId(), ValidadorPedido.normalizarNota(it.nota())), it.cantidad(),
                    Integer::sum);
        }

        Mesa mesa = mesas.buscarParaActualizar(mesaId).orElse(null);
        if (adicional) {
            ValidadorPedido.validarMesaOcupada(mesa);
        } else {
            ValidadorPedido.validarMesaDisponible(mesa);
        }

        Pedido pedido = new Pedido(mesa, mesero, claveOperacion);
        Map<Long, Integer> porProducto = new HashMap<>();
        for (Map.Entry<Linea, Integer> e : consolidado.entrySet()) {
            Long productoId = e.getKey().productoId();
            Producto p = productoId == null ? null : productos.findById(productoId).orElse(null);
            ValidadorPedido.validarProducto(p);
            if (!productos.categoriaActiva(p.getCategoria()).orElse(true)) {
                throw ReglaNegocioException.invalida("La categoría " + p.getCategoria() + " está inactiva");
            }
            ValidadorPedido.validarCantidad(e.getValue());
            // el máximo es por plato, aunque venga repartido en líneas con indicaciones distintas
            ValidadorPedido.validarCantidad(porProducto.merge(productoId, e.getValue(), Integer::sum));
            pedido.agregarDetalle(new DetallePedido(p, e.getValue(), p.getPrecio(), e.getKey().nota()));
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
        if (destino == EstadoPedido.ANULADO) {            // CC-01: sin otros pedidos, la mesa vuelve a estar libre
            Mesa mesa = pedido.getMesa();
            mesas.buscarParaActualizar(mesa.getId());
            if (!pedidos.existsByMesaIdAndEstadoInAndIdNot(mesa.getId(), EstadoPedido.ABIERTOS, pedidoId)) {
                mesa.setEstado(EstadoMesa.LIBRE);
                mesas.save(mesa);
            }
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
