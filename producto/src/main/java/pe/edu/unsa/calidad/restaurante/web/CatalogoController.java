package pe.edu.unsa.calidad.restaurante.web;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotNull;
import java.math.BigDecimal;
import java.security.Principal;
import java.util.List;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import pe.edu.unsa.calidad.restaurante.model.*;
import pe.edu.unsa.calidad.restaurante.service.CatalogoService;

/** Menú, categorías y mesas (RF-04 a RF-07 y RF-23). */
@RestController
@RequestMapping("/api")
public class CatalogoController {

    public record ProductoRequest(String nombre, BigDecimal precio, String categoria) { }

    public record ActivoRequest(@NotNull Boolean activo) { }

    public record CategoriaRequest(String nombre) { }

    public record AgotadoRequest(@NotNull Boolean agotado) { }

    public record MesaRequest(@NotNull Integer numero) { }

    public record ProductoDto(Long id, String nombre, BigDecimal precio, String categoria, boolean activo,
                              boolean agotado) {
        static ProductoDto de(Producto p) {
            return new ProductoDto(p.getId(), p.getNombre(), p.getPrecio(), p.getCategoria(), p.isActivo(), p.isAgotado());
        }
    }

    public record CategoriaDto(Long id, String nombre, boolean activa, long productos) { }

    public record MesaDto(Long id, int numero, EstadoMesa estado) {
        static MesaDto de(Mesa m) { return new MesaDto(m.getId(), m.getNumero(), m.getEstado()); }
    }

    private final CatalogoService catalogo;

    public CatalogoController(CatalogoService catalogo) { this.catalogo = catalogo; }

    @GetMapping("/productos")
    public List<ProductoDto> menu() { return catalogo.menuActivo().stream().map(ProductoDto::de).toList(); }

    @GetMapping("/productos/todos")
    public List<ProductoDto> todos() { return catalogo.menuCompleto().stream().map(ProductoDto::de).toList(); }

    @PostMapping("/productos")
    @ResponseStatus(HttpStatus.CREATED)
    public ProductoDto crear(@RequestBody ProductoRequest r, Principal p) {
        return ProductoDto.de(catalogo.crearProducto(r.nombre(), r.precio(), r.categoria(), p.getName()));
    }

    @PutMapping("/productos/{id}")
    public ProductoDto modificar(@PathVariable Long id, @RequestBody ProductoRequest r, Principal p) {
        return ProductoDto.de(catalogo.modificarProducto(id, r.nombre(), r.precio(), r.categoria(), p.getName()));
    }

    @PatchMapping("/productos/{id}/activo")
    public ProductoDto activar(@PathVariable Long id, @Valid @RequestBody ActivoRequest r, Principal p) {
        return ProductoDto.de(catalogo.cambiarActivo(id, r.activo(), p.getName()));
    }

    @PatchMapping("/productos/{id}/agotado")
    public ProductoDto agotado(@PathVariable Long id, @Valid @RequestBody AgotadoRequest r, Principal p) {
        return ProductoDto.de(catalogo.cambiarAgotado(id, r.agotado(), p.getName()));
    }

    @GetMapping("/categorias")
    public List<CategoriaDto> categorias() {
        List<Producto> productos = catalogo.menuCompleto();
        return catalogo.categorias().stream()
                .map(c -> new CategoriaDto(c.getId(), c.getNombre(), c.isActiva(),
                        productos.stream().filter(x -> x.getCategoria().equals(c.getNombre())).count()))
                .toList();
    }

    @PostMapping("/categorias")
    @ResponseStatus(HttpStatus.CREATED)
    public CategoriaDto crearCategoria(@RequestBody CategoriaRequest r, Principal p) {
        Categoria c = catalogo.crearCategoria(r.nombre(), p.getName());
        return new CategoriaDto(c.getId(), c.getNombre(), c.isActiva(), 0);
    }

    @PutMapping("/categorias/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void renombrar(@PathVariable Long id, @RequestBody CategoriaRequest r, Principal p) {
        catalogo.renombrarCategoria(id, r.nombre(), p.getName());
    }

    @PatchMapping("/categorias/{id}/activa")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void activarCategoria(@PathVariable Long id, @Valid @RequestBody ActivoRequest r, Principal p) {
        catalogo.cambiarCategoriaActiva(id, r.activo(), p.getName());
    }

    @GetMapping("/mesas")
    public List<MesaDto> mesas() { return catalogo.mesas().stream().map(MesaDto::de).toList(); }

    @PostMapping("/mesas")
    @ResponseStatus(HttpStatus.CREATED)
    public MesaDto crearMesa(@Valid @RequestBody MesaRequest r, Principal p) {
        return MesaDto.de(catalogo.crearMesa(r.numero(), p.getName()));
    }
}
