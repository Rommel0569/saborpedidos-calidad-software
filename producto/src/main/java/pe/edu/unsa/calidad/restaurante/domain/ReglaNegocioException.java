package pe.edu.unsa.calidad.restaurante.domain;

/** Violacion de una regla de negocio. El estado HTTP sugerido permite respuestas controladas (RNF-16). */
public class ReglaNegocioException extends RuntimeException {

    private final int estadoHttp;

    public ReglaNegocioException(int estadoHttp, String mensaje) {
        super(mensaje);
        this.estadoHttp = estadoHttp;
    }

    public static ReglaNegocioException invalida(String mensaje) { return new ReglaNegocioException(400, mensaje); }

    public static ReglaNegocioException conflicto(String mensaje) { return new ReglaNegocioException(409, mensaje); }

    public static ReglaNegocioException prohibida(String mensaje) { return new ReglaNegocioException(403, mensaje); }

    public static ReglaNegocioException noEncontrada(String mensaje) { return new ReglaNegocioException(404, mensaje); }

    public int getEstadoHttp() { return estadoHttp; }
}
