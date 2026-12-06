"""EJ10 - Espera implicita (implicitly_wait): tiempo maximo global para localizar elementos."""
import time
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By
from base import URL, crear_driver, captura

driver = crear_driver()
try:
    driver.implicitly_wait(3)
    driver.get(URL + "/login")
    driver.find_element(By.ID, "username").send_keys("mesero1")
    driver.find_element(By.ID, "password").send_keys("mesero123")
    driver.find_element(By.ID, "btn-login").click()
    print("Tablero:", driver.find_element(By.ID, "titulo-curso").text)
    inicio = time.time()
    try:
        driver.find_element(By.ID, "elemento-que-no-existe")
    except NoSuchElementException:
        print(f"Elemento inexistente: la espera implicita agoto {time.time() - inicio:.1f} s antes de fallar")
    captura(driver, "ej10_espera_implicita")
    print("EJ10 OK")
finally:
    driver.quit()
