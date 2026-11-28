# Compila la interfaz y el servidor, y deja una imagen pequeña solo con Java y el .jar
FROM maven:3.9.9-eclipse-temurin-17 AS construccion
WORKDIR /app
COPY pom.xml .
COPY frontend/package.json frontend/package-lock.json frontend/tsconfig.json frontend/vite.config.ts frontend/index.html frontend/
COPY frontend/public frontend/public
COPY frontend/src frontend/src
COPY src src
RUN mvn -B -q package -DskipTests

FROM eclipse-temurin:17-jre
WORKDIR /app
RUN useradd --system --uid 10001 app
COPY --from=construccion /app/target/restaurante-pedidos-*.jar app.jar
USER app
ENV SPRING_PROFILES_ACTIVE=nube TZ=America/Lima
EXPOSE 8080
ENTRYPOINT ["java", "-XX:MaxRAMPercentage=70", "-Duser.timezone=America/Lima", "-jar", "app.jar"]
