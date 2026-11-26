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
    @Mock UsuarioRepository usuarios;
    @Mock PasswordEncoder encoder;
    @Mock EventoAuditoriaRepository eventos;

    CatalogoService catalogo;
    UsuarioService usuarioService;

    @BeforeEach
    void preparar() {
        AuditoriaService auditoria = new AuditoriaService(eventos);
        catalogo = new CatalogoService(productos, mesas, auditoria);
        usuarioService = new UsuarioService(usuarios, encoder, auditoria);
        when(productos.save(any(Producto.class))).thenAnswer(i -> i.getArgument(0));
        when(mesas.save(any(Mesa.class))).thenAnswer(i -> i.getArgument(0));
        when(usuarios.save(any(Usuario.class))).thenAnswer(i -> i.getArgument(0));
        when(encoder.encode(any())).thenAnswer(i -> "HASH(" + i.getArgument(0) + ")");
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
        when(productos.findByActivoTrueOrderByCategoriaAscNombreAsc()).thenReturn(List.of());
        when(productos.findAll()).thenReturn(List.of());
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
        when(usuarios.findAll()).thenReturn(List.of(u));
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
}
