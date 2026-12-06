"""EJ8 - Ir a la pagina anterior o a la siguiente: navegar por el historial del navegador."""
from base import URL, crear_driver, esperar, ingresar, captura

driver = crear_driver()
try:
    ingresar(driver, "admin", "admin123")
    driver.get(URL + "/admin/usuarios")
    esperar(driver, "tabla-usuarios")
    driver.get(URL + "/admin/categorias")
    esperar(driver, "tabla-categorias")
    driver.back()
    esperar(driver, "tabla-usuarios")
    assert driver.current_url.endswith("/admin/usuarios")
    driver.forward()
    esperar(driver, "tabla-categorias")
    assert driver.current_url.endswith("/admin/categorias")
    captura(driver, "ej08_navegacion")
    print("EJ8 OK: atras y adelante conservan la sesion y las pantallas")
finally:
    driver.quit()
