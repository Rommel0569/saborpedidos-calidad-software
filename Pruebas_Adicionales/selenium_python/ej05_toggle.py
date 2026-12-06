"""EJ5 - Accionar un interruptor (toggle): desactivar y reactivar un usuario desde administracion."""
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from base import URL, crear_driver, esperar, ingresar, captura

driver = crear_driver()
try:
    ingresar(driver, "admin", "admin123")
    driver.get(URL + "/admin/usuarios")
    esperar(driver, "tabla-usuarios")
    boton = esperar(driver, "btn-activo-cocina1")
    antes = boton.text
    boton.click()
    time.sleep(1)
    captura(driver, "ej05_toggle_1")
    # Hallazgo de la primera corrida: el aviso verde (toast) tapaba el boton y el segundo clic fallo con
    # ElementClickInterceptedException. Se espera de forma explicita a que el aviso desaparezca.
    WebDriverWait(driver, 15).until(EC.invisibility_of_element_located((By.CSS_SELECTOR, ".aviso")))
    esperar(driver, "btn-activo-cocina1").click()   # vuelve al estado original
    time.sleep(1)
    captura(driver, "ej05_toggle_2")
    print(f"Texto del boton antes: {antes!r}; despues de dos clics: {driver.find_element(By.ID, 'btn-activo-cocina1').text!r}")
    assert driver.find_element(By.ID, "btn-activo-cocina1").text == antes
    print("EJ5 OK")
finally:
    driver.quit()
