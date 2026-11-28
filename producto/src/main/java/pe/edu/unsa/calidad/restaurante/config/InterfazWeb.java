package pe.edu.unsa.calidad.restaurante.config;

import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.config.annotation.ViewControllerRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

/** Las rutas de la aplicación React se sirven con su página principal; React decide qué mostrar. */
@Configuration
public class InterfazWeb implements WebMvcConfigurer {

    static final String[] RUTAS = {"/login", "/mesero", "/mesero/nuevo", "/cocina", "/caja", "/pedidos",
            "/admin", "/admin/categorias", "/admin/usuarios", "/admin/reportes", "/acceso-denegado"};

    @Override
    public void addViewControllers(ViewControllerRegistry registro) {
        for (String ruta : RUTAS) {
            registro.addViewController(ruta).setViewName("forward:/index.html");
        }
    }
}
