package pe.edu.unsa.calidad.restaurante.web;

import jakarta.validation.Valid;
import java.math.BigDecimal;
import java.security.Principal;
import java.util.List;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import pe.edu.unsa.calidad.restaurante.service.PagoService;
import pe.edu.unsa.calidad.restaurante.service.UsuarioService;

/** P03: cobro de toda la cuenta de una mesa. */
@RestController
public class CajaController {

    public record CuentaDto(BigDecimal total, BigDecimal cambio, List<Long> pedidos) { }

    private final PagoService pagos;
    private final UsuarioService usuarios;

    public CajaController(PagoService pagos, UsuarioService usuarios) {
        this.pagos = pagos;
        this.usuarios = usuarios;
    }

    @PostMapping("/api/mesas/{id}/cobro")
    @ResponseStatus(HttpStatus.CREATED)
    public CuentaDto cobrar(@PathVariable Long id, @Valid @RequestBody PedidoController.PagoRequest r, Principal principal) {
        PagoService.Cuenta c = pagos.cobrarMesa(id, r.monto(), usuarios.porUsername(principal.getName()),
                r.forma(), r.referencia());
        return new CuentaDto(c.total(), c.cambio(), c.pagos().stream().map(p -> p.getPedido().getId()).toList());
    }
}
