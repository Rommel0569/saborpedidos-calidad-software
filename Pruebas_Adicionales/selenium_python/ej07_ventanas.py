"""EJ7 - Cambiar de ventana o pestana: abrir una segunda pestana con la consulta de pedidos y volver a la primera."""
from selenium.webdriver.common.by import By
from base import URL, crear_driver, esperar, ingresar, captura

driver = crear_driver()
try:
    ingresar(driver, "admin", "admin123")
    principal = driver.current_window_handle
    driver.switch_to.new_window("tab")
    driver.get(URL + "/pedidos")
    esperar(driver, "form-consulta")
    print("Pestanas abiertas:", len(driver.window_handles))
    captura(driver, "ej07_segunda_pestana")
    driver.close()
    driver.switch_to.window(principal)
    assert driver.find_element(By.ID, "usuario-actual").text == "admin"
    print("EJ7 OK: de vuelta en la pestana principal, la sesion sigue abierta")
finally:
    driver.quit()
