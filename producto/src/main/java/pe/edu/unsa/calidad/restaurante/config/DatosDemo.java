package pe.edu.unsa.calidad.restaurante.config;

import java.math.BigDecimal;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.env.Environment;
import org.springframework.security.crypto.password.PasswordEncoder;
import pe.edu.unsa.calidad.restaurante.model.*;
import pe.edu.unsa.calidad.restaurante.repository.*;

/**
 * Datos iniciales (solo si la base está vacía). En local usa claves de demostración documentadas en el README;
 * en el perfil "nube" las claves se leen del entorno y deben ser largas.
 */
@Configuration
public class DatosDemo {

    @Bean
    CommandLineRunner cargarDatos(UsuarioRepository usuarios, MesaRepository mesas, CategoriaRepository categorias,
                                  ProductoRepository productos, PasswordEncoder encoder, Environment entorno) {
        return args -> {
            if (usuarios.count() > 0) {
                return;
            }
            String admin = clave(entorno, "admin");
            String mesero = clave(entorno, "mesero");
            String cocina = clave(entorno, "cocina");
            String cajero = clave(entorno, "cajero");
            usuarios.save(new Usuario("admin", encoder.encode(admin), "Administrador General", Rol.ADMIN));
            usuarios.save(new Usuario("mesero1", encoder.encode(mesero), "Mesero Uno", Rol.MESERO));
            usuarios.save(new Usuario("cocina1", encoder.encode(cocina), "Cocinero Uno", Rol.COCINA));
            usuarios.save(new Usuario("cajero1", encoder.encode(cajero), "Cajero Uno", Rol.CAJERO));

            int cantidadMesas = entorno.getProperty("restaurante.mesas-demo", Integer.class, 8);
            for (int i = 1; i <= cantidadMesas; i++) {
                mesas.save(new Mesa(i));
            }
            for (String c : new String[] {"Entradas", "Fondos", "Bebidas", "Postres"}) {
                categorias.save(new Categoria(c));
            }
            productos.save(new Producto("Ceviche clásico", new BigDecimal("32.50"), "Entradas"));
            productos.save(new Producto("Papa a la huancaína", new BigDecimal("14.00"), "Entradas"));
            productos.save(new Producto("Lomo saltado", new BigDecimal("28.90"), "Fondos"));
            productos.save(new Producto("Ají de gallina", new BigDecimal("24.00"), "Fondos"));
            productos.save(new Producto("Rocoto relleno", new BigDecimal("22.50"), "Fondos"));
            productos.save(new Producto("Chicha morada (jarra)", new BigDecimal("12.00"), "Bebidas"));
            productos.save(new Producto("Gaseosa personal", new BigDecimal("5.00"), "Bebidas"));
            productos.save(new Producto("Suspiro limeño", new BigDecimal("11.50"), "Postres"));
            Producto agotado = new Producto("Cuy chactado", new BigDecimal("65.00"), "Fondos");
            agotado.setActivo(false);
            productos.save(agotado);
        };
    }

    private static String clave(Environment entorno, String usuario) {
        String valor = entorno.getRequiredProperty("restaurante.claves." + usuario);
        int minimo = entorno.getProperty("restaurante.claves.longitud-minima", Integer.class, 6);
        if (valor.length() < minimo) {
            throw new IllegalStateException(
                    "La clave inicial de '" + usuario + "' debe tener al menos " + minimo + " caracteres");
        }
        return valor;
    }
}
