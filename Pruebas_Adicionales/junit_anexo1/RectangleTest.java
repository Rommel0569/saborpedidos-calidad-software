package anexo1;

import static org.junit.jupiter.api.Assertions.*;

import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

/**
 * Anexo 1 de la guia PRAC07 llevado a JUnit 5. A diferencia del ejemplo de la guia (que captura el AssertionError y
 * solo imprime el mensaje, de modo que la prueba nunca falla), aqui las aserciones SI hacen fallar la prueba.
 */
class RectangleTest {

    private Rectangle r;

    @BeforeEach
    void preparar() { System.out.println("Setup for test complete."); }

    @AfterEach
    void terminar() { System.out.println("Test complete."); }

    @Test
    @DisplayName("Test 1: el constructor por defecto deja alto y ancho en 0")
    void valoresPorDefecto() {
        r = new Rectangle();
        assertEquals(0, r.getH());
        assertEquals(0, r.getW());
    }

    @Test
    @DisplayName("Test 2: el area por defecto es 0")
    void areaPorDefecto() {
        r = new Rectangle();
        assertEquals(0, r.getA());
    }

    @Test
    @DisplayName("Test 3: el segundo constructor asigna alto, ancho y area")
    void constructorConValores() {
        r = new Rectangle(10, 20);
        assertAll(() -> assertEquals(10, r.getH()), () -> assertEquals(20, r.getW()), () -> assertEquals(200, r.getA()));
    }

    @ParameterizedTest(name = "Test 4: i={0} -> alto {1}, ancho {2}, area {3}")
    @CsvSource({"0,0,0,0", "1,2,3,6", "2,4,6,24", "3,6,9,54", "4,8,12,96"})
    void variosRectangulos(int i, int h, int w, int area) {
        r = new Rectangle(2 * i, 3 * i);
        assertAll(() -> assertEquals(h, r.getH()), () -> assertEquals(w, r.getW()), () -> assertEquals(area, r.getA()));
    }

    @ParameterizedTest(name = "Test 5: i={0} tras setH(11*i) y setW(7*i) el area es {1}")
    @CsvSource({"0,0", "1,77", "2,308", "3,693", "4,1232"})
    void modificarValores(int i, int area) {
        r = new Rectangle(2 * i, 3 * i);
        r.setH(11 * i);
        r.setW(7 * i);
        assertAll(() -> assertEquals(11 * i, r.getH()), () -> assertEquals(7 * i, r.getW()), () -> assertEquals(area, r.getA()));
    }

    @Test
    @DisplayName("Test 6: toString describe alto, ancho y area")
    void descripcion() {
        assertEquals("Rectangle: height=10; width=20; area=200.", new Rectangle(10, 20).toString());
    }

    @Test
    @DisplayName("Prueba de limite: valores negativos dan area negativa (la clase no los valida)")
    void valoresNegativosNoSeValidan() {
        // Hallazgo para el informe: la clase del anexo no protege contra alto o ancho negativos.
        assertTrue(new Rectangle(-3, 4).getA() < 0);
    }
}
