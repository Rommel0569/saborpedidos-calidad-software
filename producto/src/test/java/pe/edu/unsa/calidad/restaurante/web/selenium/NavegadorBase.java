package pe.edu.unsa.calidad.restaurante.web.selenium;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.Optional;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.extension.ExtensionContext;
import org.junit.jupiter.api.extension.TestExecutionExceptionHandler;
import org.junit.jupiter.api.extension.RegisterExtension;
import org.openqa.selenium.By;
import org.openqa.selenium.OutputType;
import org.openqa.selenium.TakesScreenshot;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.chrome.ChromeOptions;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.test.context.ActiveProfiles;

/**
 * Base de las pruebas de aceptacion (G09). Selenium WebDriver + Chrome. El controlador lo gestiona
 * Selenium Manager (incluido en selenium-java 4.25). Modo sin cabeza por defecto; para ver el navegador:
 * mvn test -Dtest="*IT" -Dnavegador.visible=true
 */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@ActiveProfiles("test")
public abstract class NavegadorBase {

    @LocalServerPort
    protected int puerto;

    protected WebDriver driver;
    protected WebDriverWait espera;

    /** Se ejecuta ANTES de @AfterEach, cuando el navegador sigue abierto: guarda captura y URL del fallo. */
    @RegisterExtension
    final TestExecutionExceptionHandler capturaDeFallos = (ctx, causa) -> {
        try {
            Path dir = Path.of("target", "capturas-selenium");
            Files.createDirectories(dir);
            String nombre = ctx.getDisplayName().replaceAll("[^A-Za-z0-9_-]", "_");
            byte[] png = ((TakesScreenshot) driver).getScreenshotAs(OutputType.BYTES);
            Files.write(dir.resolve(nombre + ".png"), png);
            Files.writeString(dir.resolve(nombre + ".txt"), driver.getCurrentUrl() + "\n\n" + driver.getPageSource());
        } catch (IOException | RuntimeException e) {
            System.err.println("No se pudo guardar la captura: " + e.getMessage());
        }
        throw causa;
    };

    @BeforeEach
    void abrirNavegador() {
        if ("edge".equalsIgnoreCase(System.getProperty("navegador"))) {      // RNF-08: segundo navegador
            org.openqa.selenium.edge.EdgeOptions eo = new org.openqa.selenium.edge.EdgeOptions();
            if (!Boolean.getBoolean("navegador.visible")) {
                eo.addArguments("--headless=new");
            }
            eo.addArguments("--window-size=1366,900", "--disable-gpu", "--no-sandbox",
                    "--disable-features=PasswordLeakDetection,PasswordManagerOnboarding,SafetyCheck");
            eo.setExperimentalOption("prefs", java.util.Map.of(
                    "credentials_enable_service", false, "profile.password_manager_enabled", false));
            driver = new org.openqa.selenium.edge.EdgeDriver(eo);
            espera = new WebDriverWait(driver, Duration.ofSeconds(10));
            return;
        }
        ChromeOptions op = new ChromeOptions();
        if (!Boolean.getBoolean("navegador.visible")) {
            op.addArguments("--headless=new");
        }
        op.addArguments("--window-size=1366,900", "--disable-gpu", "--no-sandbox",
                "--disable-features=PasswordLeakDetection,PasswordManagerOnboarding,SafetyCheck",
                "--disable-save-password-bubble", "--disable-notifications");
        // Evita avisos del gestor de contrasenas de Chrome (las credenciales demo son debiles a proposito).
        op.setExperimentalOption("prefs", java.util.Map.of(
                "credentials_enable_service", false,
                "profile.password_manager_enabled", false,
                "profile.password_manager_leak_detection", false));
        try {
            driver = new ChromeDriver(op);
        } catch (org.openqa.selenium.SessionNotCreatedException e) {
            // Selenium Manager puede resolver un controlador en cache de otra version: un reintento lo corrige.
            driver = new ChromeDriver(op);
        }
        espera = new WebDriverWait(driver, Duration.ofSeconds(10));
    }

    @AfterEach
    void cerrarNavegador() {
        if (driver != null) {
            driver.quit();
        }
    }

    protected String url(String ruta) { return "http://localhost:" + puerto + ruta; }

    protected WebElement porId(String id) {
        return espera.until(ExpectedConditions.visibilityOfElementLocated(By.id(id)));
    }

    protected void escribir(String id, String texto) {
        WebElement e = porId(id);
        e.clear();
        e.sendKeys(texto);
    }

    /**
     * Clic que espera a que la navegacion termine antes de continuar.
     * DEF-08/DEF-09: (1) solo se reintenta la LOCALIZACION de la pagina actual; el clic se ejecuta una unica vez.
     * (2) Si Chrome responde "Node with given id does not belong to the document" mientras se espera la navegacion,
     * significa que el documento ya cambio (la pagina anterior desaparecio) y se considera navegacion completada.
     * (3) Si el elemento esta visible pero no es clicable (cubierto por un aviso del navegador) se hace clic por JavaScript.
     * Las aserciones de cada prueba siguen verificando el resultado en el producto.
     */
    protected void clic(String id) {
        WebElement pagina = null;
        for (int intento = 1; pagina == null; intento++) {
            try {
                pagina = driver.findElement(By.tagName("html"));
            } catch (org.openqa.selenium.WebDriverException e) {
                if (intento >= 3) {
                    throw e;
                }
            }
        }
        final WebElement anterior = pagina;
        try {
            espera.until(ExpectedConditions.elementToBeClickable(By.id(id))).click();
        } catch (org.openqa.selenium.TimeoutException noClicable) {
            ((org.openqa.selenium.JavascriptExecutor) driver).executeScript("arguments[0].click()", driver.findElement(By.id(id)));
        }
        espera.until(d -> {
            try {
                anterior.isEnabled();
                return false;                                   // la pagina anterior sigue viva
            } catch (org.openqa.selenium.WebDriverException obsoleto) {
                return true;                                    // obsoleta o "no pertenece al documento": ya navego
            }
        });
        espera.until(d -> {
            try {
                return "complete".equals(((org.openqa.selenium.JavascriptExecutor) d).executeScript("return document.readyState"));
            } catch (org.openqa.selenium.WebDriverException e) {
                return false;
            }
        });
    }

    protected void login(String usuario, String clave) {
        driver.get(url("/login"));
        escribir("username", usuario);
        escribir("password", clave);
        clic("btn-login");
    }

    protected void logout() { clic("btn-logout"); }

    protected String textoDe(String id) { return porId(id).getText(); }

    /** Registra un pedido de Lomo saltado (producto 3, S/ 28.90) en la mesa indicada y devuelve el id. */
    protected long crearPedidoLomo(int mesa, int cantidad) {
        login("mesero1", "mesero123");
        clic("btn-nuevo-" + mesa);
        escribir("cantidad-3", String.valueOf(cantidad));
        clic("btn-confirmar");
        String msg = textoDe("msg-ok");
        Matcher m = Pattern.compile("#(\\d+)").matcher(msg);
        if (!m.find()) {
            throw new AssertionError("No se encontro el id del pedido en: " + msg);
        }
        long id = Long.parseLong(m.group(1));
        logout();
        return id;
    }

    protected void cocinaPrepara(long id) {
        login("cocina1", "cocina123");
        clic("btn-iniciar-" + id);
        porId("msg-ok");
        clic("btn-listo-" + id);
        porId("msg-ok");
        logout();
    }

    protected void meseroEntrega(long id) {
        login("mesero1", "mesero123");
        clic("btn-entregar-" + id);
        porId("msg-ok");
        logout();
    }

    protected Optional<String> ignorar() { return Optional.empty(); }
}
