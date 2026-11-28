package pe.edu.unsa.calidad.restaurante.service;

import java.math.BigDecimal;
import java.util.Comparator;
import java.util.List;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import pe.edu.unsa.calidad.restaurante.domain.ReglaNegocioException;
import pe.edu.unsa.calidad.restaurante.model.Categoria;
import pe.edu.unsa.calidad.restaurante.model.Mesa;
import pe.edu.unsa.calidad.restaurante.model.Producto;
import pe.edu.unsa.calidad.restaurante.repository.CategoriaRepository;
import pe.edu.unsa.calidad.restaurante.repository.MesaRepository;
import pe.edu.unsa.calidad.restaurante.repository.ProductoRepository;

/** RF-04, RF-05, RF-06, RF-07, RF-23: gestión y consulta de menú, categorías y mesas. */
@Service
public class CatalogoService {

    private static final BigDecimal PRECIO_MAXIMO = new BigDecimal("99999.99");

    private final ProductoRepository productos;
    private final MesaRepository mesas;
    private final CategoriaRepository categorias;
    private final AuditoriaService auditoria;

    public CatalogoService(ProductoRepository productos, MesaRepository mesas, CategoriaRepository categorias,
                           AuditoriaService auditoria) {
        this.productos = productos;
        this.mesas = mesas;
        this.categorias = categorias;
        this.auditoria = auditoria;
    }

    // ------------------------------------------------------------------ productos

    @Transactional
    public Producto crearProducto(String nombre, BigDecimal precio, String categoria, String actor) {
        String limpio = validarNombreProducto(nombre);
        validarPrecio(precio);
        Categoria c = categoriaUtilizable(categoria);
        if (productos.existsByNombreIgnoreCase(limpio)) {
            throw ReglaNegocioException.conflicto("Ya existe un producto con ese nombre");
        }
        Producto p = productos.save(new Producto(limpio, precio, c.getNombre()));
        auditoria.registrar(actor, "PRODUCTO_CREADO", "Producto", p.getId(), "OK");
        return p;
    }

    /** RF-04: edición. Los pedidos ya registrados conservan su precio histórico (regla 10). */
    @Transactional
    public Producto modificarProducto(Long id, String nombre, BigDecimal precio, String categoria, String actor) {
        Producto p = producto(id);
        String limpio = validarNombreProducto(nombre);
        validarPrecio(precio);
        // un producto puede conservar su categoría aunque esta se haya desactivado, pero no mudarse a una inactiva
        boolean mismaCategoria = categoria != null && p.getCategoria().equalsIgnoreCase(categoria.trim());
        Categoria c = mismaCategoria ? categoriaExistente(categoria) : categoriaUtilizable(categoria);
        if (productos.existsByNombreIgnoreCaseAndIdNot(limpio, id)) {
            throw ReglaNegocioException.conflicto("Ya existe un producto con ese nombre");
        }
        String antes = p.getPrecio().toPlainString();
        p.setNombre(limpio);
        p.setPrecio(precio);
        p.setCategoria(c.getNombre());
        auditoria.registrar(actor, "PRODUCTO_MODIFICADO", "Producto", id,
                "precio " + antes + " -> " + precio.toPlainString());
        return productos.save(p);
    }

    @Transactional
    public Producto cambiarActivo(Long id, boolean activo, String actor) {
        Producto p = producto(id);
        p.setActivo(activo);
        auditoria.registrar(actor, activo ? "PRODUCTO_ACTIVADO" : "PRODUCTO_DESACTIVADO", "Producto", id, "OK");
        return productos.save(p);
    }

    /** Cocina avisa que un plato se acabó, o que vuelve a estar disponible. */
    @Transactional
    public Producto cambiarAgotado(Long id, boolean agotado, String actor) {
        Producto p = producto(id);
        p.setAgotado(agotado);
        auditoria.registrar(actor, agotado ? "PRODUCTO_AGOTADO" : "PRODUCTO_DISPONIBLE", "Producto", id, "OK");
        return productos.save(p);
    }

    @Transactional(readOnly = true)
    public List<Producto> menuActivo() { return productos.menuDisponible(); }

    @Transactional(readOnly = true)
    public List<Producto> menuCompleto() { return productos.findAllByOrderByCategoriaAscNombreAsc(); }

    private Producto producto(Long id) {
        return productos.findById(id)
                .orElseThrow(() -> ReglaNegocioException.noEncontrada("El producto no existe"));
    }

    private static String validarNombreProducto(String nombre) {
        if (nombre == null || nombre.isBlank()) {
            throw ReglaNegocioException.invalida("El nombre del producto es obligatorio");
        }
        if (nombre.trim().length() > 80) {
            throw ReglaNegocioException.invalida("El nombre admite como máximo 80 caracteres");
        }
        return nombre.trim();
    }

    private static void validarPrecio(BigDecimal precio) {
        if (precio == null || precio.signum() <= 0) {
            throw ReglaNegocioException.invalida("El precio debe ser mayor que cero");
        }
        if (precio.stripTrailingZeros().scale() > 2 || precio.compareTo(PRECIO_MAXIMO) > 0) {
            throw ReglaNegocioException.invalida("El precio admite hasta 2 decimales y como máximo 99999.99");
        }
    }

    // ------------------------------------------------------------------ categorías

    @Transactional(readOnly = true)
    public List<Categoria> categorias() { return categorias.findAllByOrderByNombreAsc(); }

    @Transactional
    public Categoria crearCategoria(String nombre, String actor) {
        String limpio = validarNombreCategoria(nombre);
        if (categorias.findByNombreIgnoreCase(limpio).isPresent()) {
            throw ReglaNegocioException.conflicto("Ya existe la categoría " + limpio);
        }
        Categoria c = categorias.save(new Categoria(limpio));
        auditoria.registrar(actor, "CATEGORIA_CREADA", "Categoria", c.getId(), "OK");
        return c;
    }

    @Transactional
    public Categoria renombrarCategoria(Long id, String nombre, String actor) {
        Categoria c = categoria(id);
        String limpio = validarNombreCategoria(nombre);
        categorias.findByNombreIgnoreCase(limpio).filter(otra -> !id.equals(otra.getId())).ifPresent(otra -> {
            throw ReglaNegocioException.conflicto("Ya existe la categoría " + limpio);
        });
        String antes = c.getNombre();
        c.setNombre(limpio);           // la base de datos propaga el cambio a los productos
        auditoria.registrar(actor, "CATEGORIA_MODIFICADA", "Categoria", id, antes + " -> " + limpio);
        return categorias.save(c);
    }

    @Transactional
    public Categoria cambiarCategoriaActiva(Long id, boolean activa, String actor) {
        Categoria c = categoria(id);
        c.setActiva(activa);
        auditoria.registrar(actor, activa ? "CATEGORIA_ACTIVADA" : "CATEGORIA_DESACTIVADA", "Categoria", id, "OK");
        return categorias.save(c);
    }

    private Categoria categoria(Long id) {
        return categorias.findById(id)
                .orElseThrow(() -> ReglaNegocioException.noEncontrada("La categoría no existe"));
    }

    private Categoria categoriaExistente(String nombre) {
        String limpio = validarNombreCategoria(nombre);
        return categorias.findByNombreIgnoreCase(limpio)
                .orElseThrow(() -> ReglaNegocioException.invalida("La categoría " + limpio + " no existe"));
    }

    private Categoria categoriaUtilizable(String nombre) {
        Categoria c = categoriaExistente(nombre);
        if (!c.isActiva()) {
            throw ReglaNegocioException.invalida("La categoría " + c.getNombre() + " está inactiva");
        }
        return c;
    }

    private static String validarNombreCategoria(String nombre) {
        if (nombre == null || nombre.isBlank()) {
            throw ReglaNegocioException.invalida("La categoría es obligatoria");
        }
        if (nombre.trim().length() > 40) {
            throw ReglaNegocioException.invalida("La categoría admite como máximo 40 caracteres");
        }
        return nombre.trim();
    }

    // ------------------------------------------------------------------ mesas

    @Transactional
    public Mesa crearMesa(int numero, String actor) {
        if (numero <= 0) {
            throw ReglaNegocioException.invalida("El número de mesa debe ser positivo");
        }
        if (mesas.findAll().stream().anyMatch(m -> m.getNumero() == numero)) {
            throw ReglaNegocioException.conflicto("Ya existe la mesa " + numero);
        }
        Mesa m = mesas.save(new Mesa(numero));
        auditoria.registrar(actor, "MESA_CREADA", "Mesa", m.getId(), "OK");
        return m;
    }

    @Transactional(readOnly = true)
    public List<Mesa> mesas() {
        return mesas.findAll().stream().sorted(Comparator.comparingInt(Mesa::getNumero)).toList();
    }
}
