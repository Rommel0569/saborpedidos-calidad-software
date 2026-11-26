package pe.edu.unsa.calidad.restaurante.repository;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import pe.edu.unsa.calidad.restaurante.model.EstadoPedido;
import pe.edu.unsa.calidad.restaurante.model.Pedido;

public interface PedidoRepository extends JpaRepository<Pedido, Long> {

    Optional<Pedido> findByClaveOperacion(String claveOperacion);

    List<Pedido> findByEstadoInOrderByFechaCreacionAsc(List<EstadoPedido> estados);

    List<Pedido> findAllByOrderByIdDesc();

    @Query("select p from Pedido p where (:estado is null or p.estado = :estado) "
            + "and (:mesaId is null or p.mesa.id = :mesaId) order by p.id desc")
    List<Pedido> buscar(@Param("estado") EstadoPedido estado, @Param("mesaId") Long mesaId);
}
