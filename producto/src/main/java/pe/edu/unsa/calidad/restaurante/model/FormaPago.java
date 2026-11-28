package pe.edu.unsa.calidad.restaurante.model;

/** Cómo pagó el cliente. YAPE solo se registra: el cajero verifica el abono en su teléfono. */
public enum FormaPago {
    EFECTIVO("Efectivo"), YAPE("Yape");

    private final String etiqueta;

    FormaPago(String etiqueta) { this.etiqueta = etiqueta; }

    public String getEtiqueta() { return etiqueta; }
}
