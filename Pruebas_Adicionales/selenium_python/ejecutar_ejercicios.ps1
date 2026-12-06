# Ejecuta los ejercicios EJ1, EJ3 a EJ10 y EJ27 contra SaborPedidos y guarda la salida y las capturas en evidencias\
# Antes: levantar el producto (mvn spring-boot:run o java -jar) en http://localhost:8080
param([string]$Url = "http://localhost:8080")
$env:SABOR_URL = $Url
pip install -r requirements.txt | Out-Null
New-Item -ItemType Directory -Force -Path evidencias | Out-Null
$ejercicios = "ej01_prueba_funcionamiento.py","ej03_unittest.py","ej04_xpath.py","ej05_toggle.py","ej06_select.py","ej07_ventanas.py","ej08_atras_adelante.py","ej09_espera_explicita.py","ej10_espera_implicita.py","ej27_edge.py"
foreach ($e in $ejercicios) {
    Write-Host "=== $e ===" -ForegroundColor Cyan
    python $e 2>&1 | Tee-Object -FilePath ("evidencias\" + $e.Replace(".py", ".txt"))
}
