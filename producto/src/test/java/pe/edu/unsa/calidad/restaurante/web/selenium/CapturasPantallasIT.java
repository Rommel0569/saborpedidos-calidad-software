package pe.edu.unsa.calidad.restaurante.web.selenium;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.openqa.selenium.OutputType;
import org.openqa.selenium.TakesScreenshot;

/**
 * No verifica reglas: recorre los tres procesos y guarda capturas de las pantallas reales en target/capturas-manual/
 * para el manual de usuario y la comparacion mockups vs producto (G03). Se ejecuta con: mvn test -Dtest=CapturasPantallasIT
 */
class CapturasPantallasIT extends NavegadorBase {

    private int n = 0;

    private void foto(String nombre) {
        try {
            Path dir = Path.of("target", "capturas-manual");
            Files.createDirectories(dir);
            byte[] png = ((TakesScreenshot) driver).getScreenshotAs(OutputType.BYTES);
            Files.write(dir.resolve(String.format("%02d_%s.png", ++n, nombre)), png);
        } catch (IOException e) {
            throw new IllegalStateException(e);
        }
    }

    @Test
    @DisplayName("CP-01 captura de pantallas de los tres procesos")
    void recorrido() {
        ir("/login");
        foto("login");
        login("mesero1", "mesero123");
        foto("mesero_tablero");
        clic("btn-nuevo-10");
        escribir("cantidad-3", "2");
        escribir("cantidad-7", "1");
        foto("nuevo_pedido");
        clic("btn-confirmar");
        foto("pedido_registrado");
        String msg = textoDe("msg-ok");
        long id = Long.parseLong(msg.replaceAll(".*#(\\d+).*", "$1"));
        logout();

        login("cocina1", "cocina123");
        foto("cocina_pendiente");
        clic("btn-iniciar-" + id);
        foto("cocina_en_preparacion");
        clic("btn-listo-" + id);
        logout();

        login("mesero1", "mesero123");
        foto("mesero_listo_para_entregar");
        clic("btn-entregar-" + id);
        logout();

        login("cajero1", "cajero123");
        escribir("recibido-" + id, "100");
        foto("caja_cobro");
        clic("btn-cobrar-" + id);
        foto("caja_cobrado");
        logout();

        login("admin", "admin123");
        ir("/admin");
        foto("admin_menu_mesas");
        clic("btn-editar-3");
        foto("admin_editar_producto");
        ir("/admin/categorias");
        foto("admin_categorias");
        ir("/admin/usuarios");
        foto("admin_usuarios");
        clic("btn-rol-mesero1");
        foto("admin_cambiar_rol");
        ir("/admin/reportes");
        foto("admin_reportes_auditoria");
        ir("/pedidos");
        clic("btn-historial-" + id);
        foto("consulta_historial");
        logout();

        login("mesero1", "mesero123");
        ir("/caja");
        foto("acceso_denegado");
    }
}
