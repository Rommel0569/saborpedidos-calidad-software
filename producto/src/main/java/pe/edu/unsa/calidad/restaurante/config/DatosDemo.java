package pe.edu.unsa.calidad.restaurante.config;

import java.math.BigDecimal;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.crypto.password.PasswordEncoder;
import pe.edu.unsa.calidad.restaurante.model.*;
import pe.edu.unsa.calidad.restaurante.repository.*;

/**
 * Datos semilla de demostracion (solo si la base esta vacia). Las credenciales se documentan en el README
 * y NO deben usarse en sistemas reales. La cantidad de mesas es configurable para pruebas de carga.
 */
@Configuration
public class DatosDemo {

    @Bean
    CommandLineRunner cargarDatos(UsuarioRepository usuarios, MesaRepository mesas, ProductoRepository productos,
                                  PasswordEncoder encoder,
                                  @org.springframework.beans.factory.annotation.Value("${restaurante.mesas-demo:8}") int cantidadMesas) {
        return args -> {
            if (usuarios.count() > 0) {
                return;
            }
            usuarios.save(new Usuario("admin", encoder.encode("admin123"), "Administrador General", Rol.ADMIN));
            usuarios.save(new Usuario("mesero1", encoder.encode("mesero123"), "Mesero Uno", Rol.MESERO));
            usuarios.save(new Usuario("cocina1", encoder.encode("cocina123"), "Cocinero Uno", Rol.COCINA));
            usuarios.save(new Usuario("cajero1", encoder.encode("cajero123"), "Cajero Uno", Rol.CAJERO));

            for (int i = 1; i <= cantidadMesas; i++) {
                mesas.save(new Mesa(i));
            }
            productos.save(new Producto("Ceviche clasico", new BigDecimal("32.50"), "Entradas"));
            productos.save(new Producto("Papa a la huancaina", new BigDecimal("14.00"), "Entradas"));
            productos.save(new Producto("Lomo saltado", new BigDecimal("28.90"), "Fondos"));
            productos.save(new Producto("Aji de gallina", new BigDecimal("24.00"), "Fondos"));
            productos.save(new Producto("Rocoto relleno", new BigDecimal("22.50"), "Fondos"));
            productos.save(new Producto("Chicha morada (jarra)", new BigDecimal("12.00"), "Bebidas"));
            productos.save(new Producto("Gaseosa personal", new BigDecimal("5.00"), "Bebidas"));
            productos.save(new Producto("Suspiro limeno", new BigDecimal("11.50"), "Postres"));
            Producto agotado = new Producto("Cuy chactado", new BigDecimal("65.00"), "Fondos");
            agotado.setActivo(false);
            productos.save(agotado);
        };
    }
}
