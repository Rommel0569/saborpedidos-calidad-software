"""EJ27 - Navegador alterno. La guia usa Internet Explorer, ya descontinuado (Microsoft lo retiro en 2022):
se adapta a Microsoft Edge, que es su reemplazo. Si Chrome no esta instalado se usa Brave (Chromium) como segundo navegador."""
import os
from selenium.webdriver.common.by import By
from base import crear_driver, ingresar, captura

def instalado(nav):
    rutas = {"chrome": [r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"],
             "brave": [r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"],
             "edge": [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]}
    return any(os.path.exists(r) for r in rutas[nav])


for navegador in ("chrome", "brave", "edge"):
    if not instalado(navegador):
        print(f"EJ27 OMITIDO {navegador}: no esta instalado en este equipo")
        continue
    try:
        driver = crear_driver(navegador)
    except Exception as e:
        print(f"EJ27 OMITIDO {navegador}: no disponible ({type(e).__name__})")
        continue
    try:
        ingresar(driver, "mesero1", "mesero123")
        assert driver.find_element(By.ID, "rol-actual").text == "Mesero"
        captura(driver, f"ej27_{navegador}")
        print(f"EJ27 OK en {navegador}: {driver.capabilities['browserName']} {driver.capabilities['browserVersion']}")
    finally:
        driver.quit()
