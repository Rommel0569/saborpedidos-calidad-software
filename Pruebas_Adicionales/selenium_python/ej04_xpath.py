"""EJ4 - Buscar elementos por XPath: localizar la fila de un usuario y su rol en la tabla de administracion."""
from selenium.webdriver.common.by import By
from base import URL, crear_driver, esperar, ingresar, captura

driver = crear_driver()
try:
    ingresar(driver, "admin", "admin123")
    driver.get(URL + "/admin/usuarios")
    esperar(driver, "tabla-usuarios")
    fila = driver.find_element(By.XPATH, "//table[@id='tabla-usuarios']//tr[td[normalize-space()='mesero1']]")
    rol = fila.find_element(By.XPATH, "./td[3]").text
    estado = fila.find_element(By.XPATH, "./td[4]//span").text
    print(f"mesero1 -> rol: {rol}; estado: {estado}")
    assert rol == "Mesero"
    captura(driver, "ej04_xpath_usuarios")
    print("EJ4 OK")
finally:
    driver.quit()
