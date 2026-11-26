package pe.edu.unsa.calidad.restaurante;

import static org.junit.jupiter.api.Assertions.*;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.Callable;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.ActiveProfiles;
import pe.edu.unsa.calidad.restaurante.domain.ReglaNegocioException;
import pe.edu.unsa.calidad.restaurante.model.EstadoPedido;
import pe.edu.unsa.calidad.restaurante.model.Usuario;
import pe.edu.unsa.calidad.restaurante.repository.PedidoRepository;
import pe.edu.unsa.calidad.restaurante.service.PedidoService;
import pe.edu.unsa.calidad.restaurante.service.PedidoService.ItemSolicitud;
import pe.edu.unsa.calidad.restaurante.service.UsuarioService;

/** RNF-10: en 20 intentos concurrentes de crear pedido sobre la misma mesa, nunca se confirman dos pedidos abiertos. */
@SpringBootTest
@ActiveProfiles("test")
class ConcurrenciaIT {

    @Autowired PedidoService pedidos;
    @Autowired UsuarioService usuarios;
    @Autowired PedidoRepository repositorio;

    @Test
    @DisplayName("CO-01 [RNF-10/RF-08] 20 intentos simultaneos sobre la misma mesa: exactamente 1 pedido abierto")
    void unaSolaConfirmacionPorMesa() throws Exception {
        final int intentos = 20;
        final long mesaId = 12L;                       // mesa dedicada a esta prueba
        Usuario mesero = usuarios.porUsername("mesero1");
        ExecutorService pool = Executors.newFixedThreadPool(intentos);
        CountDownLatch salida = new CountDownLatch(1);
        AtomicInteger exitos = new AtomicInteger();
        AtomicInteger conflictos = new AtomicInteger();
        List<Future<?>> futuros = new ArrayList<>();
        for (int i = 0; i < intentos; i++) {
            Callable<Void> tarea = () -> {
                salida.await();                        // todos arrancan a la vez
                try {
                    pedidos.crear(mesaId, List.of(new ItemSolicitud(3L, 1)), null, mesero);
                    exitos.incrementAndGet();
                } catch (ReglaNegocioException e) {
                    assertEquals(409, e.getEstadoHttp());
                    conflictos.incrementAndGet();
                }
                return null;
            };
            futuros.add(pool.submit(tarea));
        }
        salida.countDown();
        for (Future<?> f : futuros) {
            f.get();
        }
        pool.shutdown();

        assertEquals(1, exitos.get(), "Solo un intento puede confirmarse");
        assertEquals(intentos - 1, conflictos.get());
        long abiertos = repositorio.buscar(null, mesaId).stream()
                .filter(p -> p.getEstado() != EstadoPedido.CERRADO).count();
        assertEquals(1, abiertos, "La mesa no puede tener dos pedidos abiertos");
    }
}
