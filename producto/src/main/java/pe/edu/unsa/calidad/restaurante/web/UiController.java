package pe.edu.unsa.calidad.restaurante.web;

import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.math.BigDecimal;
import java.security.Principal;
import java.time.LocalDate;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import org.springframework.security.core.Authentication;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;
import pe.edu.unsa.calidad.restaurante.domain.ReglaNegocioException;
import pe.edu.unsa.calidad.restaurante.model.*;
import pe.edu.unsa.calidad.restaurante.service.*;

/** Interfaz web server-side (Thymeleaf). Toda regla se valida de nuevo en los servicios. */
@Controller
public class UiController {

    private final PedidoService pedidos;
    private final PagoService pagos;
    private final CatalogoService catalogo;
    private final ReporteService reportes;
    private final UsuarioService usuarios;
    private final AuditoriaService auditoria;

    public UiController(PedidoService pedidos, PagoService pagos, CatalogoService catalogo,
                        ReporteService reportes, UsuarioService usuarios, AuditoriaService auditoria) {
        this.pedidos = pedidos; this.pagos = pagos; this.catalogo = catalogo;
        this.reportes = reportes; this.usuarios = usuarios; this.auditoria = auditoria;
    }

    private Usuario actual(Principal p) { return usuarios.porUsername(p.getName()); }

    private String volver(RedirectAttributes ra, String destino, Runnable accion, String mensajeOk) {
        try {
            accion.run();
            ra.addFlashAttribute("ok", mensajeOk);
        } catch (ReglaNegocioException e) {
            ra.addFlashAttribute("error", e.getMessage());
        }
        return "redirect:" + destino;
    }

    @GetMapping("/")
    public String inicio(Authentication auth) {
        String rol = auth.getAuthorities().iterator().next().getAuthority();
        return switch (rol) {
            case "ROLE_ADMIN" -> "redirect:/admin";
            case "ROLE_MESERO" -> "redirect:/mesero";
            case "ROLE_COCINA" -> "redirect:/cocina";
            default -> "redirect:/caja";
        };
    }

    @GetMapping("/login")
    public String login() { return "login"; }

    @RequestMapping("/acceso-denegado")
    public String denegado(HttpServletResponse resp) {
        resp.setStatus(403);
        return "acceso-denegado";
    }

    // ---------------- Mesero (P01 y entrega de P02) ----------------

    @GetMapping("/mesero")
    public String mesero(Model m) {
        m.addAttribute("mesas", catalogo.mesas());
        m.addAttribute("pedidos", pedidos.porEstados(
                List.of(EstadoPedido.PENDIENTE, EstadoPedido.EN_PREPARACION, EstadoPedido.LISTO, EstadoPedido.ENTREGADO)));
        return "mesero";
    }

    @GetMapping("/mesero/nuevo")
    public String nuevo(@RequestParam Long mesaId, Model m, RedirectAttributes ra) {
        Mesa mesa = catalogo.mesas().stream().filter(x -> x.getId().equals(mesaId)).findFirst().orElse(null);
        if (mesa == null || mesa.getEstado() != EstadoMesa.LIBRE) {
            ra.addFlashAttribute("error", "La mesa seleccionada no esta disponible");
            return "redirect:/mesero";
        }
        m.addAttribute("mesa", mesa);
        m.addAttribute("menu", catalogo.menuActivo());
        m.addAttribute("clave", UUID.randomUUID().toString());
        return "pedido-nuevo";
    }

    @PostMapping("/mesero/pedidos")
    public String crear(@RequestParam Long mesaId, @RequestParam String clave,
                        @RequestParam Map<String, String> params, Principal p, RedirectAttributes ra) {
        List<PedidoService.ItemSolicitud> items = new java.util.ArrayList<>();
        try {
            for (Map.Entry<String, String> e : params.entrySet()) {
                if (e.getKey().startsWith("cantidad_") && !e.getValue().isBlank()) {
                    int cant = Integer.parseInt(e.getValue().trim());
                    if (cant != 0) {
                        items.add(new PedidoService.ItemSolicitud(Long.parseLong(e.getKey().substring(9)), cant));
                    }
                }
            }
            Pedido ped = pedidos.crear(mesaId, items, clave, actual(p));
            ra.addFlashAttribute("ok", "Pedido #" + ped.getId() + " registrado. Total S/ " + ped.getTotal());
            return "redirect:/mesero";
        } catch (NumberFormatException e) {
            ra.addFlashAttribute("error", "Las cantidades deben ser numeros enteros");
        } catch (ReglaNegocioException e) {
            ra.addFlashAttribute("error", e.getMessage());
        }
        return "redirect:/mesero/nuevo?mesaId=" + mesaId;
    }

    /** CC-01 (RF-25): anular un pedido que sigue PENDIENTE; la mesa queda libre. */
    @PostMapping("/mesero/pedidos/{id}/anular")
    public String anular(@PathVariable Long id, Principal p, RedirectAttributes ra) {
        return volver(ra, "/mesero",
                () -> pedidos.cambiarEstado(id, EstadoPedido.ANULADO, actual(p)), "Pedido #" + id + " anulado. Mesa liberada");
    }

    @PostMapping("/mesero/pedidos/{id}/entregar")
    public String entregar(@PathVariable Long id, Principal p, RedirectAttributes ra) {
        return volver(ra, "/mesero",
                () -> pedidos.cambiarEstado(id, EstadoPedido.ENTREGADO, actual(p)), "Pedido #" + id + " entregado");
    }

    // ---------------- Cocina (P02) ----------------

    @GetMapping("/cocina")
    public String cocina(Model m) {
        m.addAttribute("pedidos", pedidos.porEstados(List.of(EstadoPedido.PENDIENTE, EstadoPedido.EN_PREPARACION)));
        return "cocina";
    }

    @PostMapping("/cocina/pedidos/{id}/avanzar")
    public String avanzar(@PathVariable Long id, @RequestParam EstadoPedido destino, Principal p, RedirectAttributes ra) {
        return volver(ra, "/cocina", () -> pedidos.cambiarEstado(id, destino, actual(p)),
                "Pedido #" + id + " actualizado a " + destino.getEtiqueta());
    }

    // ---------------- Caja (P03) ----------------

    @GetMapping("/caja")
    public String caja(Model m) {
        m.addAttribute("pedidos", pedidos.porEstados(List.of(EstadoPedido.ENTREGADO)));
        return "caja";
    }

    @PostMapping("/caja/pedidos/{id}/cobrar")
    public String cobrar(@PathVariable Long id, @RequestParam String monto, Principal p, RedirectAttributes ra) {
        BigDecimal valor;
        try {
            valor = new BigDecimal(monto.trim().replace(',', '.'));
        } catch (NumberFormatException e) {
            ra.addFlashAttribute("error", "El monto recibido no es un numero valido");
            return "redirect:/caja";
        }
        return volver(ra, "/caja", () -> {
            Pago pago = pagos.cobrar(id, valor, actual(p));
            ra.addFlashAttribute("cambio", pago.getCambio());
        }, "Pedido #" + id + " cobrado y cerrado. Mesa liberada");
    }

    // ---------------- Administracion ----------------

    @GetMapping("/admin")
    public String admin(Model m) {
        m.addAttribute("productos", catalogo.menuCompleto());
        m.addAttribute("mesas", catalogo.mesas());
        return "admin";
    }

    @PostMapping("/admin/productos")
    public String crearProducto(@RequestParam String nombre, @RequestParam String precio,
                                @RequestParam String categoria, Principal p, RedirectAttributes ra) {
        BigDecimal valor;
        try {
            valor = new BigDecimal(precio.trim().replace(',', '.'));
        } catch (NumberFormatException e) {
            ra.addFlashAttribute("error", "El precio no es un numero valido");
            return "redirect:/admin";
        }
        return volver(ra, "/admin", () -> catalogo.crearProducto(nombre, valor, categoria, p.getName()),
                "Producto creado");
    }

    @PostMapping("/admin/productos/{id}/activo")
    public String activarProducto(@PathVariable Long id, @RequestParam boolean activo, Principal p, RedirectAttributes ra) {
        return volver(ra, "/admin", () -> catalogo.cambiarActivo(id, activo, p.getName()), "Producto actualizado");
    }

    @PostMapping("/admin/mesas")
    public String crearMesa(@RequestParam int numero, Principal p, RedirectAttributes ra) {
        return volver(ra, "/admin", () -> catalogo.crearMesa(numero, p.getName()), "Mesa " + numero + " creada");
    }

    @GetMapping("/admin/usuarios")
    public String usuariosVista(Model m) {
        m.addAttribute("usuarios", usuarios.listar());
        m.addAttribute("roles", Rol.values());
        return "usuarios";
    }

    @PostMapping("/admin/usuarios")
    public String crearUsuario(@RequestParam String username, @RequestParam String password,
                               @RequestParam String nombre, @RequestParam Rol rol, Principal p, RedirectAttributes ra) {
        return volver(ra, "/admin/usuarios", () -> usuarios.crear(username, password, nombre, rol, p.getName()),
                "Usuario creado");
    }

    @PostMapping("/admin/usuarios/{id}/activo")
    public String activarUsuario(@PathVariable Long id, @RequestParam boolean activo, Principal p, RedirectAttributes ra) {
        return volver(ra, "/admin/usuarios", () -> usuarios.cambiarActivo(id, activo, p.getName()),
                "Usuario actualizado");
    }

    @GetMapping("/admin/reportes")
    public String reportes(@RequestParam(required = false) LocalDate desde,
                           @RequestParam(required = false) LocalDate hasta, Model m) {
        LocalDate d = desde != null ? desde : LocalDate.now();
        LocalDate h = hasta != null ? hasta : LocalDate.now();
        m.addAttribute("desde", d);
        m.addAttribute("hasta", h);
        try {
            m.addAttribute("reporte", reportes.ventas(d, h));
        } catch (ReglaNegocioException e) {
            m.addAttribute("error", e.getMessage());
        }
        m.addAttribute("eventos", auditoria.ultimos());
        return "reportes";
    }

    /** RF-22: exportacion CSV del mismo filtro consultado. */
    @GetMapping("/admin/reportes/csv")
    public void csv(@RequestParam LocalDate desde, @RequestParam LocalDate hasta, HttpServletResponse resp)
            throws IOException {
        ReporteService.ReporteVentas r = reportes.ventas(desde, hasta);
        resp.setContentType("text/csv; charset=UTF-8");
        resp.setHeader("Content-Disposition", "attachment; filename=ventas_" + desde + "_" + hasta + ".csv");
        StringBuilder sb = new StringBuilder("pago_id,pedido_id,fecha,total,cajero\n");
        for (Pago g : r.pagos()) {
            sb.append(g.getId()).append(',').append(g.getPedido().getId()).append(',')
              .append(g.getFecha()).append(',').append(g.getTotal()).append(',')
              .append(g.getCajero().getUsername()).append('\n');
        }
        sb.append("TOTAL,").append(r.cantidadPedidos()).append(",,").append(r.totalVentas()).append(",\n");
        resp.getWriter().write(sb.toString());
    }
}
