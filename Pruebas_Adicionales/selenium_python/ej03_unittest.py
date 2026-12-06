"""EJ3 - Uso de unittest: casos de prueba con setUp/tearDown sobre el ingreso al sistema."""
import unittest
from selenium.webdriver.common.by import By
from base import URL, crear_driver, esperar, ingresar, captura


class IngresoTest(unittest.TestCase):
    def setUp(self):
        self.driver = crear_driver()

    def tearDown(self):
        self.driver.quit()

    def test_ingreso_correcto_del_mesero(self):
        ingresar(self.driver, "mesero1", "mesero123")
        self.assertTrue(self.driver.current_url.endswith("/mesero"))
        self.assertEqual("mesero1", self.driver.find_element(By.ID, "usuario-actual").text)
        captura(self.driver, "ej03_mesero")

    def test_credenciales_invalidas_no_abren_sesion(self):
        self.driver.get(URL + "/login")
        esperar(self.driver, "username").send_keys("mesero1")
        self.driver.find_element(By.ID, "password").send_keys("incorrecta")
        self.driver.find_element(By.ID, "btn-login").click()
        esperar(self.driver, "msg-error")
        self.assertIn("/login", self.driver.current_url)


if __name__ == "__main__":
    unittest.main(verbosity=2)
