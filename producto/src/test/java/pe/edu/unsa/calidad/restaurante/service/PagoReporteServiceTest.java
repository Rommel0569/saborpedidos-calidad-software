package pe.edu.unsa.calidad.restaurante.service;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

import java.math.BigDecimal;
import java.time.LocalDate;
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

/** Componentes 6 y 7: cobro/cierre atomico y reporte de ventas. RF-16, RF-17, RF-18. */
@ExtendWith(MockitoExtension.class)
@MockitoSettings(strictness = Strictness.LENIENT)
class PagoReporteServiceTest {

    @Mock PedidoRepository pedidos;
    @Mock PagoRepository pagos;
    @Mock MesaRepository mesas;
    @Mock HistorialEstadoRepository historial;
    @Mock AuditoriaService auditoria;

    PagoService pagoService;
    ReporteService reporteService;
    Usuario cajero = new Usuario("cajero1", "h", "Caja", Rol.CAJERO);
    Usuario mesero = new Usuario("mesero1", "h", "Mesero", Rol.MESERO);
    Mesa mesa = new Mesa(1);
    Pedido pedido;

    @BeforeEach
    void preparar() {
        pagoService = new PagoService(pedidos, pagos, mesas, historial, auditoria);
        reporteService = new ReporteService(pagos);
        mesa.setEstado(EstadoMesa.OCUPADA);
        pedido = new Pedido(mesa, mesero, null);
        pedido.setEstado(EstadoPedido.ENTREGADO);
        pedido.setTotal(new BigDecimal("62.80"));
        when(pedidos.findById(1L)).thenReturn(Optional.of(pedido));
        when(pagos.save(any(Pago.class))).thenAnswer(i -> i.getArgument(0));
    }

    @Test
    @DisplayName("PU-37 [RF-16/17] cobro valido: registra pago, cierra el pedido y libera la mesa")
    void cobroValido() {
        Pago pago = pagoService.cobrar(1L, new BigDecimal("100"), cajero);
        assertEquals(new BigDecimal("37.20"), pago.getCambio());
        assertEquals(EstadoPedido.CERRADO, pedido.getEstado());
        assertEquals(EstadoMesa.LIBRE, mesa.getEstado());
        verify(auditoria).registrar(eq("cajero1"), eq("PAGO_REGISTRADO"), eq("Pedido"), eq(1L), any());
    }

    @Test
    @DisplayName("PU-38 [RF-16] monto insuficiente: no hay pago, el pedido sigue entregado y la mesa ocupada")
    void montoInsuficiente() {
        assertThrows(ReglaNegocioException.class, () -> pagoService.cobrar(1L, new BigDecimal("10"), cajero));
        verify(pagos, never()).save(any());
        assertEquals(EstadoPedido.ENTREGADO, pedido.getEstado());
        assertEquals(EstadoMesa.OCUPADA, mesa.getEstado());
    }

    @Test
    @DisplayName("PU-39 [RF-02/16] un rol distinto de caja no puede cobrar (403)")
    void rolNoCaja() {
        assertEquals(403, assertThrows(ReglaNegocioException.class,
                () -> pagoService.cobrar(1L, new BigDecimal("100"), mesero)).getEstadoHttp());
        verify(pagos, never()).save(any());
    }

    @Test
    @DisplayName("PU-40 [RF-16] pedido inexistente o ya cerrado no se cobra")
    void inexistenteOCerrado() {
        when(pedidos.findById(9L)).thenReturn(Optional.empty());
        assertEquals(404, assertThrows(ReglaNegocioException.class,
                () -> pagoService.cobrar(9L, BigDecimal.TEN, cajero)).getEstadoHttp());
        pedido.setEstado(EstadoPedido.CERRADO);
        assertEquals(409, assertThrows(ReglaNegocioException.class,
                () -> pagoService.cobrar(1L, new BigDecimal("100"), cajero)).getEstadoHttp());
    }

    @Test
    @DisplayName("PU-41 [RF-18] reporte suma los totales de los pagos del intervalo")
    void reporteSuma() {
        Pago a = new Pago(pedido, cajero, new BigDecimal("100"), new BigDecimal("62.80"), new BigDecimal("37.20"));
        Pago b = new Pago(pedido, cajero, new BigDecimal("50"), new BigDecimal("40.20"), new BigDecimal("9.80"));
        when(pagos.findByFechaBetweenOrderByFechaAsc(any(), any())).thenReturn(List.of(a, b));
        ReporteService.ReporteVentas r = reporteService.ventas(LocalDate.of(2026, 11, 1), LocalDate.of(2026, 11, 30));
        assertEquals(2, r.cantidadPedidos());
        assertEquals(new BigDecimal("103.00"), r.totalVentas());
    }

    @Test
    @DisplayName("PU-42 [RF-18] reporte sin ventas devuelve cero")
    void reporteVacio() {
        when(pagos.findByFechaBetweenOrderByFechaAsc(any(), any())).thenReturn(List.of());
        ReporteService.ReporteVentas r = reporteService.ventas(LocalDate.now(), LocalDate.now());
        assertEquals(0, r.cantidadPedidos());
        assertEquals(0, BigDecimal.ZERO.compareTo(r.totalVentas()));
    }

    @Test
    @DisplayName("PU-43 [RF-18] fechas nulas o invertidas se rechazan")
    void reporteFechasInvalidas() {
        assertThrows(ReglaNegocioException.class, () -> reporteService.ventas(null, LocalDate.now()));
        assertThrows(ReglaNegocioException.class,
                () -> reporteService.ventas(LocalDate.of(2026, 12, 2), LocalDate.of(2026, 11, 1)));
    }

    private Pedido entregado(String total) {
        Pedido p = new Pedido(mesa, mesero, null);
        p.setEstado(EstadoPedido.ENTREGADO);
        p.setTotal(new BigDecimal(total));
        return p;
    }

    private void cuentaDeLaMesa(Pedido... abiertos) {
        when(mesas.buscarParaActualizar(1L)).thenReturn(Optional.of(mesa));
        when(pedidos.findByMesaIdAndEstadoInOrderByIdAsc(eq(1L), any())).thenReturn(List.of(abiertos));
    }

    @Test
    @DisplayName("PU-80 [RF-16/17] cobrar la mesa paga todos sus pedidos, da el cambio y la libera")
    void cobrarMesaCompleta() {
        Pedido otro = entregado("11.50");
        cuentaDeLaMesa(pedido, otro);
        PagoService.Cuenta c = pagoService.cobrarMesa(1L, new BigDecimal("100"), cajero, FormaPago.EFECTIVO, null);
        assertEquals(new BigDecimal("74.30"), c.total());
        assertEquals(new BigDecimal("25.70"), c.cambio());
        assertEquals(2, c.pagos().size());
        assertEquals(0, new BigDecimal("100").compareTo(
                c.pagos().stream().map(Pago::getMontoRecibido).reduce(BigDecimal.ZERO, BigDecimal::add)));
        assertEquals(EstadoPedido.CERRADO, otro.getEstado());
        assertEquals(EstadoMesa.LIBRE, mesa.getEstado());
    }

    @Test
    @DisplayName("PU-81 [RF-16] no se cobra la mesa con pedidos sin entregar, sin pedidos o con monto corto")
    void cuentaNoCobrable() {
        Pedido pendiente = entregado("5.00");
        pendiente.setEstado(EstadoPedido.PENDIENTE);
        cuentaDeLaMesa(pedido, pendiente);
        assertEquals(409, assertThrows(ReglaNegocioException.class,
                () -> pagoService.cobrarMesa(1L, new BigDecimal("100"), cajero, null, null)).getEstadoHttp());
        cuentaDeLaMesa();
        assertEquals(409, assertThrows(ReglaNegocioException.class,
                () -> pagoService.cobrarMesa(1L, new BigDecimal("100"), cajero, null, null)).getEstadoHttp());
        cuentaDeLaMesa(pedido);
        assertThrows(ReglaNegocioException.class,
                () -> pagoService.cobrarMesa(1L, new BigDecimal("1"), cajero, null, null));
        assertEquals(404, assertThrows(ReglaNegocioException.class,
                () -> pagoService.cobrarMesa(9L, BigDecimal.TEN, cajero, null, null)).getEstadoHttp());
        assertEquals(403, assertThrows(ReglaNegocioException.class,
                () -> pagoService.cobrarMesa(1L, BigDecimal.TEN, mesero, null, null)).getEstadoHttp());
        verify(pagos, never()).save(any());
        assertEquals(EstadoMesa.OCUPADA, mesa.getEstado());
    }

    @Test
    @DisplayName("PU-82 [RF-16] cobrar un pedido no libera la mesa si le queda otro abierto")
    void cobrarUnaRonda() {
        when(pedidos.existsByMesaIdAndEstadoInAndIdNot(any(), any(), any())).thenReturn(true);
        pagoService.cobrar(1L, new BigDecimal("100"), cajero);
        assertEquals(EstadoPedido.CERRADO, pedido.getEstado());
        assertEquals(EstadoMesa.OCUPADA, mesa.getEstado());
    }

    @Test
    @DisplayName("PU-83 [RF-16] Yape guarda el numero de operacion y exige el monto exacto")
    void pagoConYape() {
        Pago pago = pagoService.cobrar(1L, new BigDecimal("62.80"), cajero, FormaPago.YAPE, " 12345678 ");
        assertEquals(FormaPago.YAPE, pago.getFormaPago());
        assertEquals("12345678", pago.getReferencia());
        assertEquals(0, pago.getCambio().signum());
    }

    @Test
    @DisplayName("PU-84 [RF-16] Yape sin operacion valida, con otro monto o repetida se rechaza")
    void yapeInvalido() {
        for (String ref : new String[] {null, "", "123", "ABC12345", "1234567890123"}) {
            assertThrows(ReglaNegocioException.class,
                    () -> pagoService.cobrar(1L, new BigDecimal("62.80"), cajero, FormaPago.YAPE, ref));
        }
        assertThrows(ReglaNegocioException.class,
                () -> pagoService.cobrar(1L, new BigDecimal("70"), cajero, FormaPago.YAPE, "12345678"));
        when(pagos.existsByReferencia("99999999")).thenReturn(true);
        assertEquals(409, assertThrows(ReglaNegocioException.class,
                () -> pagoService.cobrar(1L, new BigDecimal("62.80"), cajero, FormaPago.YAPE, "99999999")).getEstadoHttp());
        verify(pagos, never()).save(any());
    }

    @Test
    @DisplayName("PU-85 [RF-18] el reporte separa por forma de pago y ordena los platos mas vendidos")
    void reportePorFormaYPlato() {
        Producto lomo = new Producto("Lomo", new BigDecimal("28.90"), "Fondos");
        Producto chicha = new Producto("Chicha", new BigDecimal("12.00"), "Bebidas");
        Pedido a = entregado("40.90");
        a.agregarDetalle(new DetallePedido(lomo, 1, lomo.getPrecio()));
        a.agregarDetalle(new DetallePedido(chicha, 1, chicha.getPrecio()));
        Pedido b = entregado("57.80");
        b.agregarDetalle(new DetallePedido(lomo, 2, lomo.getPrecio()));
        when(pagos.findByFechaBetweenOrderByFechaAsc(any(), any())).thenReturn(List.of(
                new Pago(a, cajero, a.getTotal(), a.getTotal(), BigDecimal.ZERO),
                new Pago(b, cajero, b.getTotal(), b.getTotal(), BigDecimal.ZERO, FormaPago.YAPE, "12345678")));
        ReporteService.ReporteVentas r = reporteService.ventas(LocalDate.now(), LocalDate.now());
        assertEquals(2, r.porForma().size());
        assertEquals(new BigDecimal("57.80"), r.porForma().get(1).total());
        assertEquals("Lomo", r.masVendidos().get(0).nombre());
        assertEquals(3, r.masVendidos().get(0).cantidad());
        assertEquals(new BigDecimal("86.70"), r.masVendidos().get(0).importe());
    }
}
