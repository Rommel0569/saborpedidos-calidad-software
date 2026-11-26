package pe.edu.unsa.calidad.restaurante.service;

import java.util.List;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import pe.edu.unsa.calidad.restaurante.domain.ReglaNegocioException;
import pe.edu.unsa.calidad.restaurante.model.Rol;
import pe.edu.unsa.calidad.restaurante.model.Usuario;
import pe.edu.unsa.calidad.restaurante.repository.UsuarioRepository;

/** RF-03: gestion de usuarios. Las contrasenas se guardan con hash (RNF-14). */
@Service
public class UsuarioService {

    private final UsuarioRepository usuarios;
    private final PasswordEncoder encoder;
    private final AuditoriaService auditoria;

    public UsuarioService(UsuarioRepository usuarios, PasswordEncoder encoder, AuditoriaService auditoria) {
        this.usuarios = usuarios; this.encoder = encoder; this.auditoria = auditoria;
    }

    @Transactional
    public Usuario crear(String username, String passwordPlano, String nombre, Rol rol, String actor) {
        if (username == null || username.isBlank() || passwordPlano == null || passwordPlano.length() < 6
                || nombre == null || nombre.isBlank() || rol == null) {
            throw ReglaNegocioException.invalida("Datos de usuario incompletos (clave minima de 6 caracteres)");
        }
        if (usuarios.findByUsername(username).isPresent()) {
            throw ReglaNegocioException.conflicto("El usuario ya existe");
        }
        Usuario u = usuarios.save(new Usuario(username.trim(), encoder.encode(passwordPlano), nombre.trim(), rol));
        auditoria.registrar(actor, "USUARIO_CREADO", "Usuario", u.getId(), "rol=" + rol);
        return u;
    }

    @Transactional
    public Usuario cambiarActivo(Long id, boolean activo, String actor) {
        Usuario u = usuarios.findById(id)
                .orElseThrow(() -> ReglaNegocioException.noEncontrada("El usuario no existe"));
        u.setActivo(activo);
        auditoria.registrar(actor, activo ? "USUARIO_ACTIVADO" : "USUARIO_DESACTIVADO", "Usuario", id, "OK");
        return usuarios.save(u);
    }

    @Transactional(readOnly = true)
    public List<Usuario> listar() { return usuarios.findAll(); }

    @Transactional(readOnly = true)
    public Usuario porUsername(String username) {
        return usuarios.findByUsername(username)
                .orElseThrow(() -> ReglaNegocioException.noEncontrada("Usuario no encontrado"));
    }
}
