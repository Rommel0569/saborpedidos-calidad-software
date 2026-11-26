#!/usr/bin/env bash
# Variables y funciones comunes de G05. Uso: source 00_comun.sh
export RAIZ="/c/Users/USER/Documents/CALIDADLAB+"
export SVNBIN="$RAIZ/tools/subversion/bin"
export PATH="$SVNBIN:$PATH"
export REPO_DIR="$RAIZ/G05_Configuracion/repositorio/restaurante"
export URL="svn://localhost/restaurante"
export WC="$RAIZ/wc"
export EVID="$RAIZ/G05_Configuracion/evidencias"
mkdir -p "$EVID"

# svn con credenciales por rol (sin cache). Uso: s <usuario> <comando svn ...>
s() {
  local u="$1"; shift
  svn --username "$u" --password "clave-$u" --no-auth-cache --non-interactive "$@"
}
# Ejecuta y registra el comando y su salida en un archivo de evidencia
registrar() {
  local archivo="$1"; shift
  { echo "\$ $*"; "$@" 2>&1; echo "(codigo de salida: $?)"; echo; } | tee -a "$EVID/$archivo"
}
