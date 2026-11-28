package pe.edu.unsa.calidad.restaurante.repository;

import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import pe.edu.unsa.calidad.restaurante.model.Producto;

public interface ProductoRepository extends JpaRepository<Producto, Long> {
    /** Menú que ve el mesero: productos activos de categorías activas (RF-07, RF-23). */
    @Query("select p from Producto p where p.activo = true and p.categoria in "
            + "(select c.nombre from Categoria c where c.activa = true) order by p.categoria, p.nombre")
    List<Producto> menuDisponible();

    List<Producto> findAllByOrderByCategoriaAscNombreAsc();

    boolean existsByNombreIgnoreCase(String nombre);

    boolean existsByNombreIgnoreCaseAndIdNot(String nombre, Long id);
}
