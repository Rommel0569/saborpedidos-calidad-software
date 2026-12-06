"""EJ9 - Espera explicita (WebDriverWait): esperar a que el tablero cargue tras el ingreso, sin usar pausas fijas."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from base import URL, crear_driver, captura

driver = crear_driver()
try:
    driver.get(URL + "/login")
    WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.ID, "username"))).send_keys("mesero1")
    driver.find_element(By.ID, "password").send_keys("mesero123")
    driver.find_element(By.ID, "btn-login").click()
    WebDriverWait(driver, 10).until(EC.url_contains("/mesero"))
    WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.ID, "titulo-curso")))
    captura(driver, "ej09_espera_explicita")
    print("EJ9 OK: la espera termina en cuanto el elemento aparece, con un maximo de 10 s")
finally:
    driver.quit()
