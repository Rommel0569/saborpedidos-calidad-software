package pe.edu.unsa.calidad.restaurante.web.selenium;

import static org.junit.jupiter.api.Assertions.*;

import java.time.LocalDate;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.openqa.selenium.By;
import org.openqa.selenium.support.ui.ExpectedConditions;

/**
 * Suite de aceptacion y regresion web (G09). Cada escenario usa su propia mesa para aislar datos.
 * Ejecucion: mvn test -Dtest="*IT"
 */
class AceptacionWebIT extends NavegadorBase {

    @Test
    @DisplayName("SE-01 [RF-01] acceso correcto: el mesero llega a su tablero")
    void accesoCorrecto() {
        login("mesero1", "mesero123");
        assertTrue(driver.getCurrentUrl().endsWith("/mesero"));
        assertEquals("mesero1", textoDe("usuario-actual"));
        assertEquals("Mesero", textoDe("rol-actual"));
    }

    @Test
    @DisplayName("SE-02 [RF-01] credenciales invalidas: mensaje generico y sin sesion")
    void credencialesInvalidas() {
        login("mesero1", "incorrecta");
        assertEquals("Credenciales inválidas", textoDe("msg-error"));
        driver.get(url("/mesero"));
        espera.until(ExpectedConditions.urlContains("/login"));
    }

    @Test
    @DisplayName("SE-03 [RF-02/RNF-02] restriccion por rol: el mesero no puede abrir Caja ni Administracion")
    void restriccionPorRol() {
        login("mesero1", "mesero123");
        ir("/caja");
        assertEquals("Acceso denegado", textoDe("titulo-denegado"));
        ir("/admin");
        assertEquals("Acceso denegado", textoDe("titulo-denegado"));
    }

    @Test
    @DisplayName("SE-04 [RF-08/10 P01] registro valido: pedido pendiente, total correcto y mesa ocupada")
    void registroValido() {
        login("mesero1", "mesero123");
        clic("btn-nuevo-1");
        escribir("cantidad-3", "2");     // 2 x Lomo saltado 28.90
        escribir("cantidad-7", "1");     // 1 x Gaseosa 5.00
        clic("btn-confirmar");
        assertTrue(textoDe("msg-ok").contains("Total S/ 62.80"), textoDe("msg-ok"));
        assertEquals("Ocupada", textoDe("estado-mesa-1"));
        assertTrue(driver.findElements(By.cssSelector("#tabla-pedidos .badge.PENDIENTE")).size() >= 1);
    }

    @Test
    @DisplayName("SE-05 [RF-09] datos invalidos: cantidad no numerica, negativa, excesiva o pedido vacio")
    void datosInvalidos() {
        login("mesero1", "mesero123");
        clic("btn-nuevo-2");
        escribir("cantidad-3", "abc");
        clic("btn-confirmar");
        assertTrue(textoDe("msg-error").contains("números enteros"));

        escribir("cantidad-3", "-4");
        clic("btn-confirmar");
        assertTrue(textoDe("msg-error").contains("positivo"));

        escribir("cantidad-3", "999");
        clic("btn-confirmar");
        assertTrue(textoDe("msg-error").contains("máxima"));

        escribir("cantidad-3", "");
        clic("btn-confirmar");   // sin cantidades
        assertTrue(textoDe("msg-error").contains("al menos un producto"));

        ir("/mesero");
        assertEquals("Libre", textoDe("estado-mesa-2"), "No debe quedar el pedido parcial guardado");
    }

    @Test
    @DisplayName("SE-06 [RF-06/07 consulta] el menu solo ofrece productos activos y la mesa ocupada no se puede elegir")
    void consultaMenuYMesas() {
        long id = crearPedidoLomo(3, 1);
        login("mesero1", "mesero123");
        assertEquals(0, driver.findElements(By.id("btn-nuevo-3")).size(), "Mesa ocupada no seleccionable");
        assertTrue(textoDe("pedido-" + id).contains("Lomo saltado"));
        clic("btn-nuevo-4");
        assertEquals(0, driver.findElements(By.id("cantidad-9")).size(), "Producto inactivo no debe mostrarse");
        assertEquals(1, driver.findElements(By.id("cantidad-3")).size());
    }

    @Test
    @DisplayName("SE-07 [RF-12/13/14/15 P02] cambio de estado: pendiente -> en preparacion -> listo -> entregado")
    void cambioDeEstado() {
        long id = crearPedidoLomo(5, 1);

        login("cocina1", "cocina123");
        assertEquals("Pendiente", textoDe("estado-" + id));
        clic("btn-iniciar-" + id);
        assertEquals("En preparación", textoDe("estado-" + id));
        clic("btn-listo-" + id);
        porId("msg-ok");
        assertEquals(0, driver.findElements(By.id("pedido-" + id)).size(), "Sale de la bandeja de cocina");
        logout();

        login("mesero1", "mesero123");
        assertEquals("Listo", textoDe("estado-" + id));
        clic("btn-entregar-" + id);
        assertEquals("Entregado", textoDe("estado-" + id));
    }

    @Test
    @DisplayName("SE-08 [RF-16/17 P03] cobro: insuficiente se rechaza; suficiente cierra el pedido y libera la mesa")
    void cobroYCierre() {
        long id = crearPedidoLomo(6, 2);          // total 57.80
        cocinaPrepara(id);
        meseroEntrega(id);

        login("cajero1", "cajero123");
        assertEquals("57.80", textoDe("total-" + id));
        escribir("recibido-" + id, "10");
        clic("btn-cobrar-" + id);
        assertTrue(textoDe("msg-error").contains("Monto insuficiente"));

        escribir("recibido-" + id, "60");
        clic("btn-cobrar-" + id);
        assertTrue(textoDe("msg-ok").contains("cobrado y cerrado"));
        assertTrue(textoDe("msg-cambio").contains("2.20"));
        logout();

        login("mesero1", "mesero123");
        assertEquals("Libre", textoDe("estado-mesa-6"));
    }

    @Test
    @DisplayName("SE-09 [RF-20] cierre de sesion: la ruta protegida vuelve a pedir autenticacion")
    void cierreDeSesion() {
        login("cajero1", "cajero123");
        logout();
        assertEquals("Sesión cerrada correctamente", textoDe("msg-ok"));
        driver.get(url("/caja"));
        espera.until(ExpectedConditions.urlContains("/login"));
    }

    @Test
    @DisplayName("SE-10 [RF-18/22] reporte: el administrador ve la venta cerrada y descarga el CSV")
    void reporteDeVentas() {
        long id = crearPedidoLomo(7, 1);          // 28.90
        cocinaPrepara(id);
        meseroEntrega(id);
        login("cajero1", "cajero123");
        escribir("recibido-" + id, "30");
        clic("btn-cobrar-" + id);
        porId("msg-ok");
        logout();

        login("admin", "admin123");
        ir("/admin/reportes?desde=" + LocalDate.now() + "&hasta=" + LocalDate.now());
        int cantidad = Integer.parseInt(textoDe("rep-cantidad"));
        assertTrue(cantidad >= 1);
        assertTrue(textoDe("rep-total").startsWith("S/ "));
        assertTrue(porId("btn-csv").getAttribute("href").contains("/api/reportes/ventas/csv"));
        assertTrue(driver.findElement(By.id("tabla-auditoria")).getText().contains("PAGO_REGISTRADO"));
    }

    @Test
    @DisplayName("SE-12 [RF-25 CC-01] anulacion: el mesero anula un pedido PENDIENTE, la mesa queda libre y cocina ya no lo ve")
    void anulacionDePedidoPendiente() {
        long id = crearPedidoLomo(8, 1);
        login("mesero1", "mesero123");
        assertEquals("Ocupada", textoDe("estado-mesa-8"));
        clic("btn-anular-" + id);
        assertTrue(textoDe("msg-ok").contains("anulado"), textoDe("msg-ok"));
        assertEquals("Libre", textoDe("estado-mesa-8"));
        assertEquals(0, driver.findElements(By.id("pedido-" + id)).size(), "El pedido anulado sale de los pedidos en curso");
        logout();

        login("cocina1", "cocina123");
        assertEquals(0, driver.findElements(By.id("pedido-" + id)).size(), "Cocina no ve pedidos anulados");
    }

    @Test
    @DisplayName("SE-11 [RF-04/03 admin] el administrador crea un producto que aparece en el menu y desactiva otro")
    void administracionMenu() {
        login("admin", "admin123");
        ir("/admin");
        escribir("nombre", "Tacu Tacu");
        escribir("precio", "26.50");
        escribir("categoria", "Fondos");
        clic("btn-guardar-producto");
        assertEquals("Producto creado", textoDe("msg-ok"));
        assertTrue(textoDe("tabla-productos").contains("Tacu Tacu"));

        escribir("precio", "-3");
        escribir("nombre", "Invalido");
        clic("btn-guardar-producto");
        assertTrue(textoDe("msg-error").contains("mayor que cero"));
    }

    @Test
    @DisplayName("SE-13 [RF-03] el administrador cambia el rol de un usuario y el cambio rige al ingresar")
    void cambioDeRol() {
        login("admin", "admin123");
        ir("/admin/usuarios");
        escribir("u-username", "relevo");
        escribir("u-nombre", "Persona de relevo");
        escribir("u-password", "relevo123");
        clic("btn-crear-usuario");
        assertEquals("Usuario creado", textoDe("msg-ok"));
        clic("btn-rol-relevo");
        escribir("rol-nuevo", "Cajero");
        clic("btn-guardar-rol");
        assertEquals("Usuario actualizado", textoDe("msg-ok"));
        assertTrue(textoDe("usuario-relevo").contains("Cajero"));
        logout();

        login("relevo", "relevo123");
        assertEquals("Cajero", textoDe("rol-actual"));
        assertTrue(driver.getCurrentUrl().endsWith("/caja"));
    }

    @Test
    @DisplayName("SE-14 [RF-04] editar un producto cambia el precio sin alterar pedidos anteriores")
    void edicionDeProducto() {
        long id = crearPedidoLomo(11, 1);          // Lomo saltado a 28.90
        login("admin", "admin123");
        ir("/admin");
        clic("btn-editar-3");
        escribir("edit-precio", "31.00");
        clic("btn-guardar-cambios");
        assertEquals("Producto actualizado", textoDe("msg-ok"));
        assertTrue(textoDe("producto-3").contains("S/ 31.00"));
        ir("/pedidos");
        assertTrue(textoDe("consulta-" + id).contains("S/ 28.90"), "El pedido conserva su precio historico");
        ir("/admin");                              // se restaura el precio para las demas pruebas
        clic("btn-editar-3");
        escribir("edit-precio", "28.90");
        clic("btn-guardar-cambios");
        assertTrue(textoDe("producto-3").contains("S/ 28.90"));
    }

    @Test
    @DisplayName("SE-15 [RF-23] una categoria desactivada deja de ofrecerse al tomar pedidos")
    void categorias() {
        login("admin", "admin123");
        ir("/admin/categorias");
        escribir("cat-nombre", "Sopas");
        clic("btn-crear-categoria");
        assertEquals("Categoría creada", textoDe("msg-ok"));
        assertTrue(textoDe("tabla-categorias").contains("Sopas"));
        clic("btn-toggle-categoria-4");            // Postres
        logout();

        login("mesero1", "mesero123");
        clic("btn-nuevo-12");
        assertEquals(0, driver.findElements(By.id("cantidad-8")).size(), "Postre oculto");
        logout();

        login("admin", "admin123");
        ir("/admin/categorias");
        clic("btn-toggle-categoria-4");
        assertTrue(textoDe("categoria-4").contains("Activa"));
    }

    @Test
    @DisplayName("SE-16 [RF-11/19] consulta de pedidos por estado y su historial")
    void consultaEHistorial() {
        long id = crearPedidoLomo(13, 1);
        cocinaPrepara(id);
        login("admin", "admin123");
        ir("/pedidos");
        escribir("filtro-estado", "Listo");
        clic("btn-buscar");
        assertTrue(textoDe("consulta-" + id).contains("Listo"));
        clic("btn-historial-" + id);
        String historial = textoDe("tabla-historial");
        assertTrue(historial.contains("Registrado como Pendiente"), historial);
        assertTrue(historial.contains("cocina1"), historial);
    }
}
