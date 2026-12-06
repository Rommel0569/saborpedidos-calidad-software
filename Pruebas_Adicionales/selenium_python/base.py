"""Utilidades comunes de los ejercicios Selenium con Python aplicados a SaborPedidos (PRAC09).
Variables de entorno: SABOR_URL (por defecto http://localhost:8080) y NAVEGADOR (chrome | edge)."""
import os
import pathlib
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

URL = os.environ.get("SABOR_URL", "http://localhost:8080").rstrip("/")
EVIDENCIAS = pathlib.Path(__file__).parent / "evidencias"
EVIDENCIAS.mkdir(exist_ok=True)


def crear_driver(navegador=None, headless=None):
    navegador = (navegador or os.environ.get("NAVEGADOR", "chrome")).lower()
    headless = os.environ.get("HEADLESS", "0") == "1" if headless is None else headless
    if navegador == "edge":
        opciones = webdriver.EdgeOptions()
        if headless:
            opciones.add_argument("--headless=new")
        driver = webdriver.Edge(options=opciones)
    else:
        opciones = webdriver.ChromeOptions()
        if navegador == "brave":
            opciones.binary_location = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
        if headless:
            opciones.add_argument("--headless=new")
        opciones.add_argument("--window-size=1280,900")
        driver = webdriver.Chrome(options=opciones)
    return driver


def esperar(driver, id_elemento, segundos=10):
    return WebDriverWait(driver, segundos).until(EC.visibility_of_element_located((By.ID, id_elemento)))


def ingresar(driver, usuario, clave):
    driver.get(URL + "/login")
    esperar(driver, "username").send_keys(usuario)
    driver.find_element(By.ID, "password").send_keys(clave)
    driver.find_element(By.ID, "btn-login").click()
    esperar(driver, "usuario-actual")


def captura(driver, nombre):
    ruta = EVIDENCIAS / f"{nombre}.png"
    driver.save_screenshot(str(ruta))
    return ruta
