"""EJ1 - Prueba de funcionamiento de Selenium: abrir el producto, comprobar titulo y formulario de ingreso."""
from selenium.webdriver.common.by import By
from base import URL, crear_driver, esperar, captura

driver = crear_driver()
try:
    driver.get(URL + "/login")
    esperar(driver, "form-login")
    print("Titulo de la pagina:", driver.title)
    print("Campos del formulario:", [e.get_attribute("id") for e in driver.find_elements(By.CSS_SELECTOR, "#form-login input")])
    assert driver.find_element(By.ID, "btn-login").is_displayed()
    captura(driver, "ej01_login")
    print("EJ1 OK: Selenium controla el navegador y el producto responde")
finally:
    driver.quit()
