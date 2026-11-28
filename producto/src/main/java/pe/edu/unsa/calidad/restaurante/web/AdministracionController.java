package pe.edu.unsa.calidad.restaurante.web;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotNull;
import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.security.Principal;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;
import pe.edu.unsa.calidad.restaurante.model.*;
import pe.edu.unsa.calidad.restaurante.service.*;

/** Usuarios, reportes y auditoría. Solo el administrador (RF-03, RF-18, RF-22, RF-24). */
@RestController
@RequestMapping("/api")
public class AdministracionController {

    public record UsuarioRequest(String username, String password, String nombre, Rol rol) { }

    public record RolRequest(@NotNull Rol rol) { }

    public record UsuarioDto(Long id, String username, String nombre, Rol rol, boolean activo) {
        static UsuarioDto de(Usuario u) {
            return new UsuarioDto(u.getId(), u.getUsername(), u.getNombre(), u.getRol(), u.isActivo());
        }
    }

    public record PagoDto(Long id, Long pedidoId, LocalDateTime fecha, BigDecimal total, String cajero, String forma,
                          String referencia) { }

    public record VentasDto(LocalDate desde, LocalDate hasta, int cantidadPedidos, BigDecimal totalVentas,
                            List<PagoDto> pagos, List<FormaDto> porForma,
                            List<ReporteService.PlatoVendido> masVendidos) { }

    public record FormaDto(String forma, int cobros, BigDecimal total) { }

    public record EventoDto(Long id, LocalDateTime fecha, String usuario, String accion, String entidad,
                            Long entidadId, String resultado) { }

    private final UsuarioService usuarios;
    private final ReporteService reportes;
    private final AuditoriaService auditoria;

    public AdministracionController(UsuarioService usuarios, ReporteService reportes, AuditoriaService auditoria) {
        this.usuarios = usuarios;
        this.reportes = reportes;
        this.auditoria = auditoria;
    }

    @GetMapping("/usuarios")
    public List<UsuarioDto> listar() { return usuarios.listar().stream().map(UsuarioDto::de).toList(); }

    @PostMapping("/usuarios")
    @ResponseStatus(HttpStatus.CREATED)
    public UsuarioDto crear(@RequestBody UsuarioRequest r, Principal p) {
        return UsuarioDto.de(usuarios.crear(r.username(), r.password(), r.nombre(), r.rol(), p.getName()));
    }

    @PatchMapping("/usuarios/{id}/rol")
    public UsuarioDto cambiarRol(@PathVariable Long id, @Valid @RequestBody RolRequest r, Principal p) {
        return UsuarioDto.de(usuarios.cambiarRol(id, r.rol(), p.getName()));
    }

    @PatchMapping("/usuarios/{id}/activo")
    public UsuarioDto activar(@PathVariable Long id, @Valid @RequestBody CatalogoController.ActivoRequest r, Principal p) {
        return UsuarioDto.de(usuarios.cambiarActivo(id, r.activo(), p.getName()));
    }

    @GetMapping("/reportes/ventas")
    @Transactional(readOnly = true)
    public VentasDto ventas(@RequestParam LocalDate desde, @RequestParam LocalDate hasta) {
        ReporteService.ReporteVentas r = reportes.ventas(desde, hasta);
        List<PagoDto> pagos = r.pagos().stream()
                .map(g -> new PagoDto(g.getId(), g.getPedido().getId(), g.getFecha(), g.getTotal(),
                        g.getCajero().getUsername(), g.getFormaPago().getEtiqueta(), g.getReferencia()))
                .toList();
        return new VentasDto(r.desde(), r.hasta(), r.cantidadPedidos(), r.totalVentas(), pagos,
                r.porForma().stream().map(f -> new FormaDto(f.forma().getEtiqueta(), f.cobros(), f.total())).toList(),
                r.masVendidos());
    }

    /** RF-22: exportación CSV del mismo filtro consultado. */
    @GetMapping("/reportes/ventas/csv")
    @Transactional(readOnly = true)
    public ResponseEntity<byte[]> csv(@RequestParam LocalDate desde, @RequestParam LocalDate hasta) {
        VentasDto r = ventas(desde, hasta);
        StringBuilder sb = new StringBuilder("pago_id,pedido_id,fecha,total,cajero,forma_pago,operacion\n");
        for (PagoDto g : r.pagos()) {
            sb.append(g.id()).append(',').append(g.pedidoId()).append(',').append(g.fecha()).append(',')
              .append(g.total()).append(',').append(celda(g.cajero())).append(',').append(g.forma()).append(',')
              .append(g.referencia() == null ? "" : g.referencia()).append('\n');
        }
        sb.append("TOTAL,").append(r.cantidadPedidos()).append(",,").append(r.totalVentas()).append(",,,\n");
        return ResponseEntity.ok()
                .contentType(new MediaType("text", "csv", StandardCharsets.UTF_8))
                .header(HttpHeaders.CONTENT_DISPOSITION,
                        "attachment; filename=ventas_" + desde + "_" + hasta + ".csv")
                .body(sb.toString().getBytes(StandardCharsets.UTF_8));
    }

    @GetMapping("/auditoria")
    public List<EventoDto> auditoria() {
        return auditoria.ultimos().stream()
                .map(e -> new EventoDto(e.getId(), e.getFecha(), e.getUsuario(), e.getAccion(), e.getEntidad(),
                        e.getEntidadId(), e.getResultado()))
                .toList();
    }

    /** Evita que un texto con comas o que empiece como fórmula altere la hoja de cálculo. */
    static String celda(String valor) {
        String v = valor.matches("^[=+\\-@].*") ? "'" + valor : valor;
        return v.matches("(?s).*[,\"\\n].*") ? "\"" + v.replace("\"", "\"\"") + "\"" : v;
    }
}
