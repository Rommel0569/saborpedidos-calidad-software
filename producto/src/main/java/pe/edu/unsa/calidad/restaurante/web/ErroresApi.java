package pe.edu.unsa.calidad.restaurante.web;

import java.util.Map;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.orm.ObjectOptimisticLockingFailureException;
import org.springframework.web.HttpRequestMethodNotSupportedException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.MissingServletRequestParameterException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;
import pe.edu.unsa.calidad.restaurante.domain.ReglaNegocioException;

/** Manejo controlado de errores (RNF-16): nunca expone trazas internas. */
@RestControllerAdvice(basePackageClasses = ErroresApi.class)
class ErroresApi {

    private static final Logger LOG = LoggerFactory.getLogger(ErroresApi.class);

    private ResponseEntity<Map<String, Object>> cuerpo(int estado, String mensaje) {
        return ResponseEntity.status(estado).body(Map.of("estado", estado, "mensaje", mensaje));
    }

    @ExceptionHandler(ReglaNegocioException.class)
    ResponseEntity<Map<String, Object>> negocio(ReglaNegocioException e) {
        return cuerpo(e.getEstadoHttp(), e.getMessage());
    }

    @ExceptionHandler({MethodArgumentNotValidException.class, HttpMessageNotReadableException.class,
            MethodArgumentTypeMismatchException.class, MissingServletRequestParameterException.class})
    ResponseEntity<Map<String, Object>> entradaInvalida(Exception e) {
        return cuerpo(400, "Solicitud inválida: revise los datos enviados");
    }

    @ExceptionHandler(HttpRequestMethodNotSupportedException.class)
    ResponseEntity<Map<String, Object>> metodo(Exception e) {
        return cuerpo(405, "Operación no permitida");
    }

    @ExceptionHandler(DataIntegrityViolationException.class)
    ResponseEntity<Map<String, Object>> integridad(Exception e) {
        return cuerpo(409, "La operación entra en conflicto con datos existentes");
    }

    @ExceptionHandler(ObjectOptimisticLockingFailureException.class)
    ResponseEntity<Map<String, Object>> concurrencia(Exception e) {
        return cuerpo(409, "Otra persona modificó el registro. Vuelva a intentar");
    }

    @ExceptionHandler(Exception.class)
    ResponseEntity<Map<String, Object>> generico(Exception e) {
        LOG.error("Error no controlado", e);
        return cuerpo(500, "Error interno del servidor");
    }
}
