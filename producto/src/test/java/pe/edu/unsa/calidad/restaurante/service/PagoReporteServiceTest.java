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
}
