package pe.edu.unsa.calidad.restaurante.web;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotNull;
import java.math.BigDecimal;
import java.security.Principal;
import java.time.Duration;
import java.time.LocalDateTime;
import java.util.List;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import pe.edu.unsa.calidad.restaurante.model.*;
import pe.edu.unsa.calidad.restaurante.service.*;

/** Procesos P01 a P03 y consulta de pedidos. Toda regla se valida en los servicios. */
@RestController
@RequestMapping("/api/pedidos")
public class PedidoController {

    public record ItemDto(@NotNull Long productoId, int cantidad, String nota) { }

    public record PedidoRequest(@NotNull Long mesaId, @NotNull List<@Valid ItemDto> items, String claveOperacion,
                                Boolean adicional) { }

    public record EstadoRequest(@NotNull EstadoPedido estado) { }

    public record PagoRequest(@NotNull BigDecimal monto, FormaPago forma, String referencia) { }

    public record LineaDto(Long productoId, String producto, int cantidad, BigDecimal precioUnitario, BigDecimal subtotal,
                           String nota) { }

    public record PedidoDto(Long id, Long mesaId, int mesaNumero, EstadoPedido estado, String estadoEtiqueta,
                            BigDecimal total, String mesero, LocalDateTime fechaCreacion, long minutos, List<LineaDto> items) {
        static PedidoDto de(Pedido p) {
            List<LineaDto> lineas = p.getDetalles().stream()
                    .map(d -> new LineaDto(d.getProducto().getId(), d.getProducto().getNombre(), d.getCantidad(),
                            d.getPrecioUnitario(), d.getSubtotal(), d.getNota()))
                    .toList();
            return new PedidoDto(p.getId(), p.getMesa().getId(), p.getMesa().getNumero(), p.getEstado(),
                    p.getEstado().getEtiqueta(), p.getTotal(), p.getMesero().getUsername(), p.getFechaCreacion(),
                    Math.max(0, Duration.between(p.getFechaCreacion(), LocalDateTime.now()).toMinutes()), lineas);
        }
    }

    public record PagoDto(Long pagoId, BigDecimal total, BigDecimal cambio) { }

    public record HistorialDto(String desde, String hasta, String usuario, LocalDateTime fecha) {
        static HistorialDto de(HistorialEstado h) {
            return new HistorialDto(h.getDesde() == null ? null : h.getDesde().getEtiqueta(),
                    h.getHasta().getEtiqueta(), h.getUsuario(), h.getFecha());
        }
    }

    private final PedidoService pedidos;
    private final PagoService pagos;
    private final UsuarioService usuarios;

    public PedidoController(PedidoService pedidos, PagoService pagos, UsuarioService usuarios) {
        this.pedidos = pedidos;
        this.pagos = pagos;
        this.usuarios = usuarios;
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public PedidoDto crear(@Valid @RequestBody PedidoRequest r, Principal principal) {
        Usuario mesero = usuarios.porUsername(principal.getName());
        List<PedidoService.ItemSolicitud> items = r.items().stream()
                .map(i -> new PedidoService.ItemSolicitud(i.productoId(), i.cantidad(), i.nota())).toList();
        return PedidoDto.de(pedidos.crear(r.mesaId(), items, r.claveOperacion(), mesero,
                Boolean.TRUE.equals(r.adicional())));
    }

    /**
     * RF-11. Con "estados" devuelve esa bandeja en orden de llegada; sin él, filtra por estado y mesa
     * con los más recientes primero.
     */
    @GetMapping
    public List<PedidoDto> buscar(@RequestParam(required = false) EstadoPedido estado,
                                  @RequestParam(required = false) Long mesaId,
                                  @RequestParam(required = false) List<EstadoPedido> estados) {
        List<Pedido> lista = estados != null && !estados.isEmpty()
                ? pedidos.porEstados(estados) : pedidos.buscar(estado, mesaId);
        return lista.stream().map(PedidoDto::de).toList();
    }

    @GetMapping("/{id}")
    public PedidoDto detalle(@PathVariable Long id) { return PedidoDto.de(pedidos.obtener(id)); }

    @PatchMapping("/{id}/estado")
    public PedidoDto cambiarEstado(@PathVariable Long id, @Valid @RequestBody EstadoRequest r, Principal principal) {
        return PedidoDto.de(pedidos.cambiarEstado(id, r.estado(), usuarios.porUsername(principal.getName())));
    }

    @PostMapping("/{id}/pagos")
    @ResponseStatus(HttpStatus.CREATED)
    public PagoDto cobrar(@PathVariable Long id, @Valid @RequestBody PagoRequest r, Principal principal) {
        Pago pago = pagos.cobrar(id, r.monto(), usuarios.porUsername(principal.getName()), r.forma(), r.referencia());
        return new PagoDto(pago.getId(), pago.getTotal(), pago.getCambio());
    }

    @GetMapping("/{id}/historial")
    public List<HistorialDto> historial(@PathVariable Long id) {
        pedidos.obtener(id);       // 404 si no existe
        return pedidos.historial(id).stream().map(HistorialDto::de).toList();
    }
}
