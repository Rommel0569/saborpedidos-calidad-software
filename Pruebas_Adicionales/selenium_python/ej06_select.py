"""EJ6 - Uso de select: elegir el rol de un usuario nuevo en la lista desplegable."""
from selenium.webdriver.support.ui import Select
from base import URL, crear_driver, esperar, ingresar, captura

driver = crear_driver()
try:
    ingresar(driver, "admin", "admin123")
    driver.get(URL + "/admin/usuarios")
    lista = Select(esperar(driver, "u-rol"))
    print("Opciones:", [o.text for o in lista.options])
    lista.select_by_value("COCINA")
    assert lista.first_selected_option.get_attribute("value") == "COCINA"
    lista.select_by_visible_text(lista.options[0].text)
    captura(driver, "ej06_select")
    print("EJ6 OK")
finally:
    driver.quit()
