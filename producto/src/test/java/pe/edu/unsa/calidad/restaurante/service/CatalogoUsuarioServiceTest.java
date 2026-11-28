package pe.edu.unsa.calidad.restaurante.service;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

import java.math.BigDecimal;
import java.util.List;
import java.util.Optional;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.mockito.junit.jupiter.MockitoSettings;
import org.mockito.quality.Strictness;
import org.springframework.security.crypto.password.PasswordEncoder;
import pe.edu.unsa.calidad.restaurante.domain.ReglaNegocioException;
import pe.edu.unsa.calidad.restaurante.model.*;
import pe.edu.unsa.calidad.restaurante.repository.*;

/** Componentes 8 y 9: catalogo (menu/mesas) y usuarios. RF-03, RF-04, RF-05, RNF-14. */
@ExtendWith(MockitoExtension.class)
@MockitoSettings(strictness = Strictness.LENIENT)
class CatalogoUsuarioServiceTest {

    @Mock ProductoRepository productos;
    @Mock MesaRepository mesas;
    @Mock CategoriaRepository categorias;
    @Mock UsuarioRepository usuarios;
    @Mock PasswordEncoder encoder;
    @Mock EventoAuditoriaRepository eventos;

    CatalogoService catalogo;
    UsuarioService usuarioService;

    @BeforeEach
    void preparar() {
        AuditoriaService auditoria = new AuditoriaService(eventos);
        catalogo = new CatalogoService(productos, mesas, categorias, auditoria);
        usuarioService = new UsuarioService(usuarios, encoder, auditoria);
        when(productos.save(any(Producto.class))).thenAnswer(i -> i.getArgument(0));
        when(mesas.save(any(Mesa.class))).thenAnswer(i -> i.getArgument(0));
        when(usuarios.save(any(Usuario.class))).thenAnswer(i -> i.getArgument(0));
        when(encoder.encode(any())).thenAnswer(i -> "HASH(" + i.getArgument(0) + ")");
        when(categorias.save(any(Categoria.class))).thenAnswer(i -> i.getArgument(0));
        when(categorias.findByNombreIgnoreCase("Entradas")).thenReturn(Optional.of(new Categoria("Entradas")));
    }

    @Test
    @DisplayName("PU-44 [RF-04] crear producto valido")
    void productoValido() {
        Producto p = catalogo.crearProducto("  Ceviche ", new BigDecimal("32.50"), "Entradas", "admin");
        assertEquals("Ceviche", p.getNombre());
        verify(eventos).save(any(EventoAuditoria.class));
    }

    @Test
    @DisplayName("PU-45 [RF-04] producto con nombre vacio, precio no positivo o sin categoria se rechaza")
    void productoInvalido() {
        assertThrows(ReglaNegocioException.class, () -> catalogo.crearProducto(" ", BigDecimal.ONE, "C", "a"));
        assertThrows(ReglaNegocioException.class, () -> catalogo.crearProducto("X", BigDecimal.ZERO, "C", "a"));
        assertThrows(ReglaNegocioException.class, () -> catalogo.crearProducto("X", null, "C", "a"));
        assertThrows(ReglaNegocioException.class, () -> catalogo.crearProducto("X", BigDecimal.ONE, "", "a"));
        verify(productos, never()).save(any());
    }

    @Test
    @DisplayName("PU-46 [RF-04] desactivar producto lo marca inactivo; inexistente lanza 404")
    void desactivarProducto() {
        Producto p = new Producto("X", BigDecimal.ONE, "C");
        when(productos.findById(1L)).thenReturn(Optional.of(p));
        when(productos.findById(2L)).thenReturn(Optional.empty());
        assertFalse(catalogo.cambiarActivo(1L, false, "admin").isActivo());
        assertTrue(catalogo.cambiarActivo(1L, true, "admin").isActivo());
        assertEquals(404, assertThrows(ReglaNegocioException.class, () -> catalogo.cambiarActivo(2L, false, "a")).getEstadoHttp());
    }

    @Test
    @DisplayName("PU-47 [RF-05] crear mesa: valida numero positivo y unicidad")
    void mesas() {
        when(mesas.findAll()).thenReturn(List.of(new Mesa(1)));
        assertEquals(2, catalogo.crearMesa(2, "admin").getNumero());
        assertEquals(409, assertThrows(ReglaNegocioException.class, () -> catalogo.crearMesa(1, "admin")).getEstadoHttp());
        assertEquals(400, assertThrows(ReglaNegocioException.class, () -> catalogo.crearMesa(0, "admin")).getEstadoHttp());
    }

    @Test
    @DisplayName("PU-48 [RF-07] consultas de menu y mesas delegan en repositorio")
    void consultas() {
        when(productos.menuDisponible()).thenReturn(List.of());
        when(productos.findAllByOrderByCategoriaAscNombreAsc()).thenReturn(List.of());
        when(mesas.findAll()).thenReturn(List.of());
        assertTrue(catalogo.menuActivo().isEmpty());
        assertTrue(catalogo.menuCompleto().isEmpty());
        assertTrue(catalogo.mesas().isEmpty());
    }

    @Test
    @DisplayName("PU-49 [RF-03/RNF-14] crear usuario guarda hash, nunca la contrasena en claro")
    void usuarioConHash() {
        when(usuarios.findByUsername("nuevo")).thenReturn(Optional.empty());
        Usuario u = usuarioService.crear("nuevo", "secreta1", "Nuevo", Rol.MESERO, "admin");
        assertEquals("HASH(secreta1)", u.getPasswordHash());
        assertNotEquals("secreta1", u.getPasswordHash());
    }

    @Test
    @DisplayName("PU-50 [RF-03] usuario duplicado (409) o datos incompletos / clave corta (400) se rechazan")
    void usuarioInvalido() {
        when(usuarios.findByUsername("dup")).thenReturn(Optional.of(new Usuario("dup", "h", "D", Rol.ADMIN)));
        assertEquals(409, assertThrows(ReglaNegocioException.class,
                () -> usuarioService.crear("dup", "secreta1", "D", Rol.ADMIN, "a")).getEstadoHttp());
        assertEquals(400, assertThrows(ReglaNegocioException.class,
                () -> usuarioService.crear("x", "123", "X", Rol.ADMIN, "a")).getEstadoHttp());
        assertEquals(400, assertThrows(ReglaNegocioException.class,
                () -> usuarioService.crear("", "secreta1", "X", Rol.ADMIN, "a")).getEstadoHttp());
        assertEquals(400, assertThrows(ReglaNegocioException.class,
                () -> usuarioService.crear("x", "secreta1", "X", null, "a")).getEstadoHttp());
    }

    @Test
    @DisplayName("PU-51 [RF-03] desactivar usuario y buscar por username")
    void desactivarYBuscar() {
        Usuario u = new Usuario("u", "h", "U", Rol.CAJERO);
        when(usuarios.findById(1L)).thenReturn(Optional.of(u));
        when(usuarios.findById(2L)).thenReturn(Optional.empty());
        when(usuarios.findByUsername("u")).thenReturn(Optional.of(u));
        when(usuarios.findByUsername("zz")).thenReturn(Optional.empty());
        when(usuarios.findAllByOrderByIdAsc()).thenReturn(List.of(u));
        assertFalse(usuarioService.cambiarActivo(1L, false, "admin").isActivo());
        assertEquals(404, assertThrows(ReglaNegocioException.class, () -> usuarioService.cambiarActivo(2L, true, "a")).getEstadoHttp());
        assertSame(u, usuarioService.porUsername("u"));
        assertThrows(ReglaNegocioException.class, () -> usuarioService.porUsername("zz"));
        assertEquals(1, usuarioService.listar().size());
    }

    @Test
    @DisplayName("PU-52 [RF-24] auditoria registra y consulta eventos")
    void auditoria() {
        AuditoriaService a = new AuditoriaService(eventos);
        a.registrar("u", "ACCION", "Ent", 1L, "OK");
        when(eventos.findTop50ByOrderByIdDesc()).thenReturn(List.of());
        assertTrue(a.ultimos().isEmpty());
        verify(eventos).save(any(EventoAuditoria.class));
    }

    @Test
    @DisplayName("PU-65 [RF-04] modificar producto cambia nombre, precio y categoria; inexistente lanza 404")
    void modificarProducto() {
        Producto p = new Producto("Lomo", new BigDecimal("28.90"), "Fondos");
        when(productos.findById(1L)).thenReturn(Optional.of(p));
        Producto cambiado = catalogo.modificarProducto(1L, " Lomo saltado ", new BigDecimal("30.00"), "Entradas", "admin");
        assertEquals("Lomo saltado", cambiado.getNombre());
        assertEquals(new BigDecimal("30.00"), cambiado.getPrecio());
        assertEquals("Entradas", cambiado.getCategoria());
        assertEquals(404, assertThrows(ReglaNegocioException.class,
                () -> catalogo.modificarProducto(2L, "X", BigDecimal.ONE, "Entradas", "a")).getEstadoHttp());
    }

    @Test
    @DisplayName("PU-66 [RF-04] precio con mas de 2 decimales, nombre repetido o categoria inexistente se rechazan")
    void modificacionInvalida() {
        Producto p = new Producto("Lomo", BigDecimal.TEN, "Entradas");
        when(productos.findById(1L)).thenReturn(Optional.of(p));
        when(productos.existsByNombreIgnoreCaseAndIdNot("Repetido", 1L)).thenReturn(true);
        assertEquals(400, assertThrows(ReglaNegocioException.class,
                () -> catalogo.modificarProducto(1L, "Lomo", new BigDecimal("1.005"), "Entradas", "a")).getEstadoHttp());
        assertEquals(409, assertThrows(ReglaNegocioException.class,
                () -> catalogo.modificarProducto(1L, "Repetido", BigDecimal.ONE, "Entradas", "a")).getEstadoHttp());
        assertEquals(400, assertThrows(ReglaNegocioException.class,
                () -> catalogo.modificarProducto(1L, "Lomo", BigDecimal.ONE, "No existe", "a")).getEstadoHttp());
        assertEquals(BigDecimal.TEN, p.getPrecio(), "No debe quedar modificado");
    }

    @Test
    @DisplayName("PU-67 [RF-23] crear, renombrar y desactivar categorias")
    void gestionDeCategorias() {
        Categoria c = catalogo.crearCategoria("  Sopas ", "admin");
        assertEquals("Sopas", c.getNombre());
        when(categorias.findById(1L)).thenReturn(Optional.of(c));
        assertEquals("Caldos", catalogo.renombrarCategoria(1L, "Caldos", "admin").getNombre());
        assertFalse(catalogo.cambiarCategoriaActiva(1L, false, "admin").isActiva());
        assertEquals(409, assertThrows(ReglaNegocioException.class,
                () -> catalogo.crearCategoria("Entradas", "a")).getEstadoHttp());
        assertEquals(400, assertThrows(ReglaNegocioException.class,
                () -> catalogo.crearCategoria(" ", "a")).getEstadoHttp());
        assertEquals(404, assertThrows(ReglaNegocioException.class,
                () -> catalogo.renombrarCategoria(9L, "X", "a")).getEstadoHttp());
    }

    @Test
    @DisplayName("PU-68 [RF-23] no se crea un producto en una categoria inactiva")
    void categoriaInactiva() {
        Categoria inactiva = new Categoria("Temporada");
        inactiva.setActiva(false);
        when(categorias.findByNombreIgnoreCase("Temporada")).thenReturn(Optional.of(inactiva));
        assertThrows(ReglaNegocioException.class, () -> catalogo.crearProducto("X", BigDecimal.ONE, "Temporada", "a"));
        verify(productos, never()).save(any());
    }

    @Test
    @DisplayName("PU-69 [RF-03] el administrador cambia el rol de otro usuario")
    void cambiarRol() {
        Usuario u = new Usuario("u", "h", "U", Rol.MESERO);
        when(usuarios.findById(1L)).thenReturn(Optional.of(u));
        assertEquals(Rol.CAJERO, usuarioService.cambiarRol(1L, Rol.CAJERO, "admin").getRol());
        assertEquals(400, assertThrows(ReglaNegocioException.class,
                () -> usuarioService.cambiarRol(1L, null, "admin")).getEstadoHttp());
        assertEquals(404, assertThrows(ReglaNegocioException.class,
                () -> usuarioService.cambiarRol(2L, Rol.COCINA, "admin")).getEstadoHttp());
    }

    @Test
    @DisplayName("PU-70 [RF-03] nadie cambia su rol ni se desactiva, y siempre queda un administrador")
    void proteccionDelAdministrador() {
        Usuario jefe = new Usuario("jefe", "h", "J", Rol.ADMIN);
        when(usuarios.findById(1L)).thenReturn(Optional.of(jefe));
        when(usuarios.countByRolAndActivoTrue(Rol.ADMIN)).thenReturn(1L);
        assertEquals(409, assertThrows(ReglaNegocioException.class,
                () -> usuarioService.cambiarRol(1L, Rol.MESERO, "jefe")).getEstadoHttp());
        assertEquals(409, assertThrows(ReglaNegocioException.class,
                () -> usuarioService.cambiarActivo(1L, false, "jefe")).getEstadoHttp());
        assertEquals(409, assertThrows(ReglaNegocioException.class,
                () -> usuarioService.cambiarRol(1L, Rol.MESERO, "otro")).getEstadoHttp());
        assertEquals(409, assertThrows(ReglaNegocioException.class,
                () -> usuarioService.cambiarActivo(1L, false, "otro")).getEstadoHttp());
        assertEquals(Rol.ADMIN, jefe.getRol());
        assertTrue(jefe.isActivo());
        when(usuarios.countByRolAndActivoTrue(Rol.ADMIN)).thenReturn(2L);
        assertFalse(usuarioService.cambiarActivo(1L, false, "otro").isActivo());
    }

    @Test
    @DisplayName("PU-86 [RF-04] cocina marca un plato como agotado y lo vuelve a ofrecer")
    void platoAgotado() {
        Producto p = new Producto("Rocoto", BigDecimal.TEN, "Fondos");
        when(productos.findById(5L)).thenReturn(Optional.of(p));
        assertTrue(catalogo.cambiarAgotado(5L, true, "cocina1").isAgotado());
        assertFalse(catalogo.cambiarAgotado(5L, false, "cocina1").isAgotado());
        assertEquals(404, assertThrows(ReglaNegocioException.class,
                () -> catalogo.cambiarAgotado(99L, true, "cocina1")).getEstadoHttp());
    }
}
