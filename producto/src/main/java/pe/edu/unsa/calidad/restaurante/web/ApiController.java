package pe.edu.unsa.calidad.restaurante.web;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import java.math.BigDecimal;
import java.security.Principal;
import java.time.LocalDate;
import java.util.List;
import java.util.Map;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import pe.edu.unsa.calidad.restaurante.domain.ReglaNegocioException;
import pe.edu.unsa.calidad.restaurante.model.*;
import pe.edu.unsa.calidad.restaurante.service.*;

/** API REST (JSON). Rutas evaluables con JMeter (G08). Autenticacion: sesion o HTTP Basic. */
@RestController
@RequestMapping("/api")
public class ApiController {

    public record ItemDto(@NotNull Long productoId, int cantidad) { }

    public record PedidoRequest(@NotNull Long mesaId, @NotEmpty List<@Valid ItemDto> items, String claveOperacion) { }

    public record EstadoRequest(@NotNull EstadoPedido estado) { }

    public record PagoRequest(@NotNull BigDecimal monto) { }

    public record ProductoRequest(String nombre, BigDecimal precio, String categoria) { }

    public record LineaDto(Long productoId, String producto, int cantidad, BigDecimal precioUnitario, BigDecimal subtotal) { }

    public record PedidoDto(Long id, Long mesaId, int mesaNumero, EstadoPedido estado, BigDecimal total,
                            String mesero, List<LineaDto> items) { }

    private final PedidoService pedidos;
    private final PagoService pagos;
    private final CatalogoService catalogo;
    private final ReporteService reportes;
    private final UsuarioService usuarios;

    public ApiController(PedidoService pedidos, PagoService pagos, CatalogoService catalogo,
                         ReporteService reportes, UsuarioService usuarios) {
        this.pedidos = pedidos; this.pagos = pagos; this.catalogo = catalogo;
        this.reportes = reportes; this.usuarios = usuarios;
    }

    static PedidoDto aDto(Pedido p) {
        List<LineaDto> lineas = p.getDetalles().stream()
                .map(d -> new LineaDto(d.getProducto().getId(), d.getProducto().getNombre(), d.getCantidad(),
                        d.getPrecioUnitario(), d.getSubtotal()))
                .toList();
        return new PedidoDto(p.getId(), p.getMesa().getId(), p.getMesa().getNumero(), p.getEstado(),
                p.getTotal(), p.getMesero().getUsername(), lineas);
    }

    @GetMapping("/auth/me")
    public Map<String, Object> yo(Principal principal) {
        Usuario u = usuarios.porUsername(principal.getName());
        return Map.of("username", u.getUsername(), "rol", u.getRol().name());
    }

    @GetMapping("/productos")
    public List<Map<String, Object>> productos() {
        return catalogo.menuActivo().stream()
                .map(p -> Map.<String, Object>of("id", p.getId(), "nombre", p.getNombre(),
                        "precio", p.getPrecio(), "categoria", p.getCategoria()))
                .toList();
    }

    @PostMapping("/productos")
    public ResponseEntity<Map<String, Object>> crearProducto(@RequestBody ProductoRequest r, Principal principal) {
        Producto p = catalogo.crearProducto(r.nombre(), r.precio(), r.categoria(), principal.getName());
        return ResponseEntity.status(HttpStatus.CREATED).body(Map.of("id", p.getId(), "nombre", p.getNombre()));
    }

    @GetMapping("/mesas")
    public List<Map<String, Object>> mesas() {
        return catalogo.mesas().stream()
                .map(m -> Map.<String, Object>of("id", m.getId(), "numero", m.getNumero(), "estado", m.getEstado()))
                .toList();
    }

    @PostMapping("/pedidos")
    public ResponseEntity<PedidoDto> crearPedido(@Valid @RequestBody PedidoRequest r, Principal principal) {
        Usuario mesero = usuarios.porUsername(principal.getName());
        List<PedidoService.ItemSolicitud> items = r.items().stream()
                .map(i -> new PedidoService.ItemSolicitud(i.productoId(), i.cantidad())).toList();
        Pedido p = pedidos.crear(r.mesaId(), items, r.claveOperacion(), mesero);
        return ResponseEntity.status(HttpStatus.CREATED).body(aDto(p));
    }

    @GetMapping("/pedidos")
    public List<PedidoDto> buscarPedidos(@RequestParam(required = false) EstadoPedido estado,
                                         @RequestParam(required = false) Long mesaId) {
        return pedidos.buscar(estado, mesaId).stream().map(ApiController::aDto).toList();
    }

    @GetMapping("/pedidos/{id}")
    public PedidoDto detalle(@PathVariable Long id) { return aDto(pedidos.obtener(id)); }

    @PatchMapping("/pedidos/{id}/estado")
    public PedidoDto cambiarEstado(@PathVariable Long id, @Valid @RequestBody EstadoRequest r, Principal principal) {
        return aDto(pedidos.cambiarEstado(id, r.estado(), usuarios.porUsername(principal.getName())));
    }

    @PostMapping("/pedidos/{id}/pagos")
    public ResponseEntity<Map<String, Object>> cobrar(@PathVariable Long id, @Valid @RequestBody PagoRequest r,
                                                      Principal principal) {
        Pago pago = pagos.cobrar(id, r.monto(), usuarios.porUsername(principal.getName()));
        return ResponseEntity.status(HttpStatus.CREATED).body(Map.of(
                "pagoId", pago.getId(), "total", pago.getTotal(), "cambio", pago.getCambio()));
    }

    @GetMapping("/reportes/ventas")
    public Map<String, Object> ventas(@RequestParam LocalDate desde, @RequestParam LocalDate hasta) {
        ReporteService.ReporteVentas r = reportes.ventas(desde, hasta);
        return Map.of("desde", r.desde(), "hasta", r.hasta(),
                "cantidadPedidos", r.cantidadPedidos(), "totalVentas", r.totalVentas());
    }

    @GetMapping("/pedidos/{id}/historial")
    public List<Map<String, Object>> historial(@PathVariable Long id) {
        return pedidos.historial(id).stream()
                .map(h -> Map.<String, Object>of("desde", String.valueOf(h.getDesde()), "hasta", h.getHasta(),
                        "usuario", h.getUsuario(), "fecha", h.getFecha().toString()))
                .toList();
    }

    /** Manejo controlado de errores (RNF-16): nunca expone trazas internas. */
    @RestControllerAdvice(assignableTypes = ApiController.class)
    static class Errores {

        private ResponseEntity<Map<String, Object>> cuerpo(int estado, String mensaje) {
            return ResponseEntity.status(estado).body(Map.of("estado", estado, "mensaje", mensaje));
        }

        @ExceptionHandler(ReglaNegocioException.class)
        ResponseEntity<Map<String, Object>> negocio(ReglaNegocioException e) {
            return cuerpo(e.getEstadoHttp(), e.getMessage());
        }

        @ExceptionHandler({org.springframework.web.bind.MethodArgumentNotValidException.class,
                org.springframework.http.converter.HttpMessageNotReadableException.class,
                org.springframework.web.method.annotation.MethodArgumentTypeMismatchException.class,
                org.springframework.web.bind.MissingServletRequestParameterException.class})
        ResponseEntity<Map<String, Object>> entradaInvalida(Exception e) {
            return cuerpo(400, "Solicitud invalida: revise los datos enviados");
        }

        @ExceptionHandler(org.springframework.dao.DataIntegrityViolationException.class)
        ResponseEntity<Map<String, Object>> integridad(Exception e) {
            return cuerpo(409, "La operacion viola una restriccion de integridad");
        }

        @ExceptionHandler(org.springframework.orm.ObjectOptimisticLockingFailureException.class)
        ResponseEntity<Map<String, Object>> concurrencia(Exception e) {
            return cuerpo(409, "El registro fue modificado por otro usuario, reintente");
        }

        @ExceptionHandler(Exception.class)
        ResponseEntity<Map<String, Object>> generico(Exception e) {
            return cuerpo(500, "Error interno del servidor");
        }
    }
}
