import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;

/** Diagnostico G08: costo de una comparacion BCrypt (factor 10, el de la aplicacion) por solicitud HTTP Basic. */
public class BcryptCosto {
    public static void main(String[] a) {
        BCryptPasswordEncoder enc = new BCryptPasswordEncoder();
        String hash = enc.encode("mesero123");
        for (int i = 0; i < 5; i++) enc.matches("mesero123", hash);          // calentamiento JIT
        int n = 40;
        long t0 = System.nanoTime();
        for (int i = 0; i < n; i++) enc.matches("mesero123", hash);
        double ms = (System.nanoTime() - t0) / 1e6 / n;
        System.out.printf("BCrypt (factor 10): %.1f ms por comparacion (promedio de %d)%n", ms, n);
    }
}
