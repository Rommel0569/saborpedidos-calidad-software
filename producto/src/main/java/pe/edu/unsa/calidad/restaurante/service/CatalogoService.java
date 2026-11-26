package pe.edu.unsa.calidad.restaurante.service;

import java.math.BigDecimal;
import java.util.List;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import pe.edu.unsa.calidad.restaurante.domain.ReglaNegocioException;
import pe.edu.unsa.calidad.restaurante.model.Mesa;
import pe.edu.unsa.calidad.restaurante.model.Producto;
import pe.edu.unsa.calidad.restaurante.repository.MesaRepository;
import pe.edu.unsa.calidad.restaurante.repository.ProductoRepository;

/** RF-04, RF-05, RF-06, RF-07: gestion y consulta de menu y mesas. */
@Service
public class CatalogoService {

    private final ProductoRepository productos;
    private final MesaRepository mesas;
    private final AuditoriaService auditoria;

    public CatalogoService(ProductoRepository productos, MesaRepository mesas, AuditoriaService auditoria) {
        this.productos = productos; this.mesas = mesas; this.auditoria = auditoria;
    }

    @Transactional
    public Producto crearProducto(String nombre, BigDecimal precio, String categoria, String actor) {
        if (nombre == null || nombre.isBlank()) {
            throw ReglaNegocioException.invalida("El nombre del producto es obligatorio");
        }
        if (precio == null || precio.signum() <= 0) {
            throw ReglaNegocioException.invalida("El precio debe ser mayor que cero");
        }
        if (categoria == null || categoria.isBlank()) {
            throw ReglaNegocioException.invalida("La categoria es obligatoria");
        }
        Producto p = productos.save(new Producto(nombre.trim(), precio, categoria.trim()));
        auditoria.registrar(actor, "PRODUCTO_CREADO", "Producto", p.getId(), "OK");
        return p;
    }

    @Transactional
    public Producto cambiarActivo(Long id, boolean activo, String actor) {
        Producto p = productos.findById(id)
                .orElseThrow(() -> ReglaNegocioException.noEncontrada("El producto no existe"));
        p.setActivo(activo);
        auditoria.registrar(actor, activo ? "PRODUCTO_ACTIVADO" : "PRODUCTO_DESACTIVADO", "Producto", id, "OK");
        return productos.save(p);
    }

    @Transactional(readOnly = true)
    public List<Producto> menuActivo() { return productos.findByActivoTrueOrderByCategoriaAscNombreAsc(); }

    @Transactional(readOnly = true)
    public List<Producto> menuCompleto() { return productos.findAll(); }

    @Transactional
    public Mesa crearMesa(int numero, String actor) {
        if (numero <= 0) {
            throw ReglaNegocioException.invalida("El numero de mesa debe ser positivo");
        }
        if (mesas.findAll().stream().anyMatch(m -> m.getNumero() == numero)) {
            throw ReglaNegocioException.conflicto("Ya existe la mesa " + numero);
        }
        Mesa m = mesas.save(new Mesa(numero));
        auditoria.registrar(actor, "MESA_CREADA", "Mesa", m.getId(), "OK");
        return m;
    }

    @Transactional(readOnly = true)
    public List<Mesa> mesas() { return mesas.findAll(); }
}
