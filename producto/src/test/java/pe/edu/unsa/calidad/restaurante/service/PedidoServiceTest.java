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
import pe.edu.unsa.calidad.restaurante.domain.ReglaNegocioException;
import pe.edu.unsa.calidad.restaurante.model.*;
import pe.edu.unsa.calidad.restaurante.repository.*;
import pe.edu.unsa.calidad.restaurante.service.PedidoService.ItemSolicitud;

/** Componente 5: servicio de pedidos aislado con dobles (Mockito). RF-08, RF-09, RF-10, RF-12, RF-21. */
@ExtendWith(MockitoExtension.class)
@MockitoSettings(strictness = Strictness.LENIENT)
class PedidoServiceTest {

    @Mock PedidoRepository pedidos;
    @Mock MesaRepository mesas;
    @Mock ProductoRepository productos;
    @Mock HistorialEstadoRepository historial;
    @Mock AuditoriaService auditoria;

    PedidoService servicio;
    Usuario mesero = new Usuario("mesero1", "h", "Mesero", Rol.MESERO);
    Usuario cocina = new Usuario("cocina1", "h", "Cocina", Rol.COCINA);
    Mesa mesa = new Mesa(1);
    Producto lomo = new Producto("Lomo", new BigDecimal("28.90"), "Fondos");
    Producto gaseosa = new Producto("Gaseosa", new BigDecimal("5.00"), "Bebidas");

    @BeforeEach
    void preparar() {
        servicio = new PedidoService(pedidos, mesas, productos, historial, auditoria);
        when(mesas.buscarParaActualizar(1L)).thenReturn(Optional.of(mesa));
        when(productos.findById(10L)).thenReturn(Optional.of(lomo));
        when(productos.findById(11L)).thenReturn(Optional.of(gaseosa));
        when(pedidos.save(any(Pedido.class))).thenAnswer(i -> i.getArgument(0));
    }

    @Test
    @DisplayName("PU-27 [RF-08/10] crear pedido valido calcula total, ocupa la mesa y audita")
    void crearValido() {
        Pedido p = servicio.crear(1L, List.of(new ItemSolicitud(10L, 2), new ItemSolicitud(11L, 1)), null, mesero);
        assertEquals(new BigDecimal("62.80"), p.getTotal());
        assertEquals(EstadoPedido.PENDIENTE, p.getEstado());
        assertEquals(2, p.getDetalles().size());
        assertEquals(EstadoMesa.OCUPADA, mesa.getEstado());
        verify(auditoria).registrar(eq("mesero1"), eq("PEDIDO_CREADO"), eq("Pedido"), any(), any());
        verify(historial).save(any(HistorialEstado.class));
    }

    @Test
    @DisplayName("PU-28 [RF-09] items repetidos del mismo producto se consolidan")
    void consolidaItems() {
        Pedido p = servicio.crear(1L, List.of(new ItemSolicitud(10L, 1), new ItemSolicitud(10L, 2)), "", mesero);
        assertEquals(1, p.getDetalles().size());
        assertEquals(3, p.getDetalles().get(0).getCantidad());
    }

    @Test
    @DisplayName("PU-29 [RF-09] producto inactivo: se rechaza y no se persiste nada (atomicidad)")
    void productoInactivoNoPersiste() {
        lomo.setActivo(false);
        assertThrows(ReglaNegocioException.class,
                () -> servicio.crear(1L, List.of(new ItemSolicitud(10L, 1)), null, mesero));
        verify(pedidos, never()).save(any());
        assertEquals(EstadoMesa.LIBRE, mesa.getEstado());
    }

    @Test
    @DisplayName("PU-30 [RF-09] cantidad invalida o producto inexistente se rechaza sin persistir")
    void entradasInvalidas() {
        assertThrows(ReglaNegocioException.class,
                () -> servicio.crear(1L, List.of(new ItemSolicitud(10L, -2)), null, mesero));
        assertThrows(ReglaNegocioException.class,
                () -> servicio.crear(1L, List.of(new ItemSolicitud(99L, 1)), null, mesero));
        assertThrows(ReglaNegocioException.class,
                () -> servicio.crear(1L, List.of(), null, mesero));
        assertThrows(ReglaNegocioException.class,
                () -> servicio.crear(1L, null, null, mesero));
        verify(pedidos, never()).save(any());
    }

    @Test
    @DisplayName("PU-31 [RF-08] mesa ocupada o inexistente se rechaza")
    void mesaNoDisponible() {
        mesa.setEstado(EstadoMesa.OCUPADA);
        assertEquals(409, assertThrows(ReglaNegocioException.class,
                () -> servicio.crear(1L, List.of(new ItemSolicitud(10L, 1)), null, mesero)).getEstadoHttp());
        when(mesas.buscarParaActualizar(7L)).thenReturn(Optional.empty());
        assertEquals(404, assertThrows(ReglaNegocioException.class,
                () -> servicio.crear(7L, List.of(new ItemSolicitud(10L, 1)), null, mesero)).getEstadoHttp());
    }

    @Test
    @DisplayName("PU-32 [RF-21] clave de operacion repetida devuelve el pedido existente sin crear otro")
    void idempotencia() {
        Pedido existente = new Pedido(mesa, mesero, "k1");
        when(pedidos.findByClaveOperacion("k1")).thenReturn(Optional.of(existente));
        Pedido p = servicio.crear(1L, List.of(new ItemSolicitud(10L, 1)), "k1", mesero);
        assertSame(existente, p);
        verify(pedidos, never()).save(any());
    }

    @Test
    @DisplayName("PU-63 [RF-25/CC-01] anular un pedido PENDIENTE lo marca ANULADO y libera la mesa")
    void anularLiberaMesa() {
        mesa.setEstado(EstadoMesa.OCUPADA);
        Pedido p = new Pedido(mesa, mesero, null);
        when(pedidos.findById(8L)).thenReturn(Optional.of(p));
        Pedido r = servicio.cambiarEstado(8L, EstadoPedido.ANULADO, mesero);
        assertEquals(EstadoPedido.ANULADO, r.getEstado());
        assertEquals(EstadoMesa.LIBRE, mesa.getEstado());
        verify(mesas).save(mesa);
        verify(auditoria).registrar(eq("mesero1"), eq("PEDIDO_ESTADO"), eq("Pedido"), eq(8L), eq("PENDIENTE->ANULADO"));
    }

    @Test
    @DisplayName("PU-64 [RF-25/CC-01] anular un pedido en preparacion se rechaza y la mesa sigue ocupada")
    void anularEnPreparacionRechazado() {
        mesa.setEstado(EstadoMesa.OCUPADA);
        Pedido p = new Pedido(mesa, mesero, null);
        p.setEstado(EstadoPedido.EN_PREPARACION);
        when(pedidos.findById(9L)).thenReturn(Optional.of(p));
        assertThrows(ReglaNegocioException.class, () -> servicio.cambiarEstado(9L, EstadoPedido.ANULADO, mesero));
        assertEquals(EstadoMesa.OCUPADA, mesa.getEstado());
        assertEquals(EstadoPedido.EN_PREPARACION, p.getEstado());
    }

    @Test
    @DisplayName("PU-33 [RF-12/19] cambio de estado valido registra historial y auditoria")
    void cambiarEstadoValido() {
        Pedido p = new Pedido(mesa, mesero, null);
        when(pedidos.findById(5L)).thenReturn(Optional.of(p));
        Pedido r = servicio.cambiarEstado(5L, EstadoPedido.EN_PREPARACION, cocina);
        assertEquals(EstadoPedido.EN_PREPARACION, r.getEstado());
        verify(historial).save(any(HistorialEstado.class));
        verify(auditoria).registrar(eq("cocina1"), eq("PEDIDO_ESTADO"), eq("Pedido"), eq(5L), any());
    }

    @Test
    @DisplayName("PU-34 [RF-15] transicion invalida no cambia el estado ni registra historial")
    void cambiarEstadoInvalido() {
        Pedido p = new Pedido(mesa, mesero, null);
        when(pedidos.findById(5L)).thenReturn(Optional.of(p));
        assertThrows(ReglaNegocioException.class, () -> servicio.cambiarEstado(5L, EstadoPedido.ENTREGADO, mesero));
        assertEquals(EstadoPedido.PENDIENTE, p.getEstado());
        verify(historial, never()).save(any());
    }

    @Test
    @DisplayName("PU-35 [RF-11] pedido inexistente lanza 404")
    void pedidoInexistente() {
        when(pedidos.findById(99L)).thenReturn(Optional.empty());
        assertEquals(404, assertThrows(ReglaNegocioException.class, () -> servicio.obtener(99L)).getEstadoHttp());
    }

    @Test
    @DisplayName("PU-36 [RF-11/19] consultas delegan en los repositorios")
    void consultas() {
        when(pedidos.buscar(EstadoPedido.LISTO, null)).thenReturn(List.of());
        when(pedidos.findByEstadoInOrderByFechaCreacionAsc(any())).thenReturn(List.of());
        when(historial.findByPedidoIdOrderByIdAsc(1L)).thenReturn(List.of());
        assertTrue(servicio.buscar(EstadoPedido.LISTO, null).isEmpty());
        assertTrue(servicio.porEstados(List.of(EstadoPedido.PENDIENTE)).isEmpty());
        assertTrue(servicio.historial(1L).isEmpty());
    }

    @Test
    @DisplayName("PU-74 [RF-08] se agrega otro pedido a la cuenta de una mesa ocupada")
    void pedidoAdicional() {
        mesa.setEstado(EstadoMesa.OCUPADA);
        Pedido p = servicio.crear(1L, List.of(new ItemSolicitud(10L, 1)), null, mesero, true);
        assertEquals(EstadoPedido.PENDIENTE, p.getEstado());
        assertEquals(EstadoMesa.OCUPADA, mesa.getEstado());
    }

    @Test
    @DisplayName("PU-75 [RF-08/RNF-10] no hay adicional en mesa libre, ni pedido nuevo en mesa ocupada")
    void adicionalSoloEnMesaOcupada() {
        assertEquals(409, assertThrows(pe.edu.unsa.calidad.restaurante.domain.ReglaNegocioException.class,
                () -> servicio.crear(1L, List.of(new ItemSolicitud(10L, 1)), null, mesero, true)).getEstadoHttp());
        mesa.setEstado(EstadoMesa.OCUPADA);
        assertThrows(pe.edu.unsa.calidad.restaurante.domain.ReglaNegocioException.class,
                () -> servicio.crear(1L, List.of(new ItemSolicitud(10L, 1)), null, mesero));
        verify(pedidos, never()).save(any());
    }

    @Test
    @DisplayName("PU-76 [RF-08] cada indicacion distinta es una linea; las iguales se juntan")
    void indicacionesPorPlato() {
        Pedido p = servicio.crear(1L, List.of(new ItemSolicitud(10L, 1, "  sin   cebolla "),
                new ItemSolicitud(10L, 2, "sin cebolla"), new ItemSolicitud(10L, 1, " ")), null, mesero);
        assertEquals(2, p.getDetalles().size());
        assertEquals("sin cebolla", p.getDetalles().get(0).getNota());
        assertEquals(3, p.getDetalles().get(0).getCantidad());
        assertNull(p.getDetalles().get(1).getNota());
    }

    @Test
    @DisplayName("PU-77 [RF-09] indicacion demasiado larga o mas de 50 unidades repartidas se rechazan")
    void limitesDeIndicacionYCantidad() {
        assertThrows(pe.edu.unsa.calidad.restaurante.domain.ReglaNegocioException.class,
                () -> servicio.crear(1L, List.of(new ItemSolicitud(10L, 1, "x".repeat(121))), null, mesero));
        assertThrows(pe.edu.unsa.calidad.restaurante.domain.ReglaNegocioException.class, () -> servicio.crear(1L,
                List.of(new ItemSolicitud(10L, 30, "a"), new ItemSolicitud(10L, 30, "b")), null, mesero));
        verify(pedidos, never()).save(any());
    }

    @Test
    @DisplayName("PU-78 [RF-09/23] un plato agotado o de categoria inactiva no se puede pedir")
    void agotadoOCategoriaInactiva() {
        lomo.setAgotado(true);
        assertTrue(assertThrows(pe.edu.unsa.calidad.restaurante.domain.ReglaNegocioException.class,
                () -> servicio.crear(1L, List.of(new ItemSolicitud(10L, 1)), null, mesero)).getMessage().contains("agotado"));
        lomo.setAgotado(false);
        when(productos.categoriaActiva(lomo.getCategoria())).thenReturn(Optional.of(false));
        assertThrows(pe.edu.unsa.calidad.restaurante.domain.ReglaNegocioException.class,
                () -> servicio.crear(1L, List.of(new ItemSolicitud(10L, 1)), null, mesero));
        verify(pedidos, never()).save(any());
    }

    @Test
    @DisplayName("PU-79 [RF-25] anular un pedido no libera la mesa si le queda otro abierto")
    void anularConOtroPedidoAbierto() {
        mesa.setEstado(EstadoMesa.OCUPADA);
        Pedido p = new Pedido(mesa, mesero, null);
        when(pedidos.findById(8L)).thenReturn(Optional.of(p));
        when(pedidos.existsByMesaIdAndEstadoInAndIdNot(any(), any(), any())).thenReturn(true);
        servicio.cambiarEstado(8L, EstadoPedido.ANULADO, mesero);
        assertEquals(EstadoPedido.ANULADO, p.getEstado());
        assertEquals(EstadoMesa.OCUPADA, mesa.getEstado());
    }
}
