# Ejecuta el Anexo 1 (Rectangle) con JUnit 5. Requiere Java 17 y junit-platform-console-standalone.jar en esta carpeta
# (descarga: https://repo1.maven.org/maven2/org/junit/platform/junit-platform-console-standalone/)
$jar = (Get-ChildItem -Path . -Filter "junit-platform-console-standalone*.jar" | Select-Object -First 1).FullName
if (-not $jar) { Write-Error "Falta junit-platform-console-standalone.jar en esta carpeta"; exit 1 }
New-Item -ItemType Directory -Force -Path out | Out-Null
javac -d out -cp $jar Rectangle.java RectangleTest.java
java -jar $jar execute --class-path out --scan-class-path --details=tree 2>&1 | Tee-Object -FilePath resultado_rectangle.txt
