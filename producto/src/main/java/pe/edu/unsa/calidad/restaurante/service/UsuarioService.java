package pe.edu.unsa.calidad.restaurante.service;

import java.util.List;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import pe.edu.unsa.calidad.restaurante.domain.ReglaNegocioException;
import pe.edu.unsa.calidad.restaurante.model.Rol;
import pe.edu.unsa.calidad.restaurante.model.Usuario;
import pe.edu.unsa.calidad.restaurante.repository.UsuarioRepository;

/** RF-03: gestión de usuarios. Las contraseñas se guardan con hash (RNF-14). */
@Service
public class UsuarioService {

    private final UsuarioRepository usuarios;
    private final PasswordEncoder encoder;
    private final AuditoriaService auditoria;

    public UsuarioService(UsuarioRepository usuarios, PasswordEncoder encoder, AuditoriaService auditoria) {
        this.usuarios = usuarios;
        this.encoder = encoder;
        this.auditoria = auditoria;
    }

    @Transactional
    public Usuario crear(String username, String passwordPlano, String nombre, Rol rol, String actor) {
        if (username == null || username.isBlank() || passwordPlano == null || passwordPlano.length() < 6
                || nombre == null || nombre.isBlank() || rol == null) {
            throw ReglaNegocioException.invalida("Datos de usuario incompletos (clave mínima de 6 caracteres)");
        }
        if (username.trim().length() > 40 || nombre.trim().length() > 80) {
            throw ReglaNegocioException.invalida("El usuario admite 40 caracteres y el nombre 80");
        }
        if (usuarios.findByUsername(username.trim()).isPresent()) {
            throw ReglaNegocioException.conflicto("El usuario ya existe");
        }
        Usuario u = usuarios.save(new Usuario(username.trim(), encoder.encode(passwordPlano), nombre.trim(), rol));
        auditoria.registrar(actor, "USUARIO_CREADO", "Usuario", u.getId(), "rol=" + rol);
        return u;
    }

    /** RF-03: reasignación de rol. Surte efecto en la siguiente solicitud del usuario afectado. */
    @Transactional
    public Usuario cambiarRol(Long id, Rol rol, String actor) {
        if (rol == null) {
            throw ReglaNegocioException.invalida("Debe indicar el nuevo rol");
        }
        Usuario u = usuario(id);
        if (u.getUsername().equals(actor)) {
            throw ReglaNegocioException.conflicto("No puede cambiar su propio rol");
        }
        if (rol != Rol.ADMIN) {
            protegerUltimoAdministrador(u);
        }
        Rol anterior = u.getRol();
        u.setRol(rol);
        auditoria.registrar(actor, "USUARIO_ROL_CAMBIADO", "Usuario", id, anterior + " -> " + rol);
        return usuarios.save(u);
    }

    @Transactional
    public Usuario cambiarActivo(Long id, boolean activo, String actor) {
        Usuario u = usuario(id);
        if (!activo) {
            if (u.getUsername().equals(actor)) {
                throw ReglaNegocioException.conflicto("No puede desactivar su propia cuenta");
            }
            protegerUltimoAdministrador(u);
        }
        u.setActivo(activo);
        auditoria.registrar(actor, activo ? "USUARIO_ACTIVADO" : "USUARIO_DESACTIVADO", "Usuario", id, "OK");
        return usuarios.save(u);
    }

    @Transactional(readOnly = true)
    public List<Usuario> listar() { return usuarios.findAllByOrderByIdAsc(); }

    @Transactional(readOnly = true)
    public Usuario porUsername(String username) {
        return usuarios.findByUsername(username)
                .orElseThrow(() -> ReglaNegocioException.noEncontrada("Usuario no encontrado"));
    }

    private Usuario usuario(Long id) {
        return usuarios.findById(id)
                .orElseThrow(() -> ReglaNegocioException.noEncontrada("El usuario no existe"));
    }

    private void protegerUltimoAdministrador(Usuario u) {
        if (u.getRol() == Rol.ADMIN && u.isActivo() && usuarios.countByRolAndActivoTrue(Rol.ADMIN) <= 1) {
            throw ReglaNegocioException.conflicto("Debe quedar al menos un administrador activo");
        }
    }
}
