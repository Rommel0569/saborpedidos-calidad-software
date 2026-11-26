package pe.edu.unsa.calidad.restaurante;

import static org.junit.jupiter.api.Assertions.*;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.List;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import org.springframework.boot.builder.SpringApplicationBuilder;
import org.springframework.context.ConfigurableApplicationContext;
import pe.edu.unsa.calidad.restaurante.model.EstadoMesa;
import pe.edu.unsa.calidad.restaurante.model.Pedido;
import pe.edu.unsa.calidad.restaurante.repository.MesaRepository;
import pe.edu.unsa.calidad.restaurante.repository.PedidoRepository;
import pe.edu.unsa.calidad.restaurante.service.PedidoService;
import pe.edu.unsa.calidad.restaurante.service.PedidoService.ItemSolicitud;
import pe.edu.unsa.calidad.restaurante.service.UsuarioService;

/**
 * RNF-03 (persistencia tras reiniciar) y control G06 "respaldo y restauracion" (RNF-11).
 * Arranca y detiene la aplicacion real varias veces sobre una base H2 en ARCHIVO.
 */
class RespaldoPersistenciaIT {

    @TempDir
    Path tmp;

    private ConfigurableApplicationContext arrancar() {
        String base = tmp.resolve("restaurante").toString().replace('\\', '/');
        return new SpringApplicationBuilder(RestauranteApplication.class).run(
                "--server.port=0", "--spring.datasource.url=jdbc:h2:file:" + base,
                "--spring.jpa.hibernate.ddl-auto=update", "--restaurante.mesas-demo=5", "--logging.level.root=ERROR");
    }

    private long crearPedido(ConfigurableApplicationContext ctx, long mesaId) {
        var mesero = ctx.getBean(UsuarioService.class).porUsername("mesero1");
        Pedido p = ctx.getBean(PedidoService.class).crear(mesaId, List.of(new ItemSolicitud(3L, 2)), null, mesero);
        return p.getId();
    }

    private Path archivoBd() { return tmp.resolve("restaurante.mv.db"); }

    @Test
    @DisplayName("RP-01 [RNF-03] los pedidos confirmados sobreviven al reinicio de la aplicacion")
    void persistenciaTrasReinicio() {
        long id;
        try (ConfigurableApplicationContext ctx = arrancar()) {
            id = crearPedido(ctx, 1);
        }
        try (ConfigurableApplicationContext ctx = arrancar()) {
            Pedido p = ctx.getBean(PedidoRepository.class).findById(id).orElseThrow();
            assertEquals(new java.math.BigDecimal("57.80"), p.getTotal());
            assertEquals(2, p.getDetalles().get(0).getCantidad());
            assertEquals(EstadoMesa.OCUPADA, ctx.getBean(MesaRepository.class).findById(1L).orElseThrow().getEstado());
            // los datos semilla no se duplican en el segundo arranque
            assertEquals(5, ctx.getBean(MesaRepository.class).count());
        }
    }

    @Test
    @DisplayName("RP-02 [RNF-11] respaldo y restauracion: se recupera el 100 % de los registros del respaldo")
    void respaldoYRestauracion() throws IOException {
        long idOriginal;
        try (ConfigurableApplicationContext ctx = arrancar()) {
            idOriginal = crearPedido(ctx, 1);
        }
        // --- respaldo (con la aplicacion detenida: copia consistente del archivo de base de datos)
        Path respaldo = tmp.resolve("respaldo.mv.db");
        Files.copy(archivoBd(), respaldo, StandardCopyOption.REPLACE_EXISTING);

        // --- cambios posteriores al respaldo (se perderan al restaurar, como es esperado)
        long idPosterior;
        try (ConfigurableApplicationContext ctx = arrancar()) {
            idPosterior = crearPedido(ctx, 2);
            assertEquals(2, ctx.getBean(PedidoRepository.class).count());
        }

        // --- desastre simulado y restauracion
        Files.delete(archivoBd());
        Files.copy(respaldo, archivoBd());

        try (ConfigurableApplicationContext ctx = arrancar()) {
            PedidoRepository pedidos = ctx.getBean(PedidoRepository.class);
            assertEquals(1, pedidos.count(), "Debe quedar exactamente lo que habia en el respaldo");
            assertTrue(pedidos.findById(idOriginal).isPresent());
            assertTrue(pedidos.findById(idPosterior).isEmpty(), "El pedido posterior al respaldo no debe existir");
            assertEquals(EstadoMesa.LIBRE, ctx.getBean(MesaRepository.class).findById(2L).orElseThrow().getEstado());
        }
    }
}
