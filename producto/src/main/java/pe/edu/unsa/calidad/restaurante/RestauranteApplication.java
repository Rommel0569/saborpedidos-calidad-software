package pe.edu.unsa.calidad.restaurante;

import java.util.TimeZone;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class RestauranteApplication {
    public static void main(String[] args) {
        // Los pedidos y reportes usan la hora del restaurante aunque el servidor esté en otra zona.
        TimeZone.setDefault(TimeZone.getTimeZone(System.getenv().getOrDefault("TZ", "America/Lima")));
        SpringApplication.run(RestauranteApplication.class, args);
    }
}
