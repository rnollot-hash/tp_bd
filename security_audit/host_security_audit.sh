#!/bin/bash

CRITICAL=0
WARNING=0

add_ok() {
  echo "[OK] $1"
}

add_info() {
  echo "[INFO] $1"
}

add_warning() {
  echo "[WARNING] $1"
  WARNING=$((WARNING+1))
}

add_critical() {
  echo "[CRITICAL] $1"
  CRITICAL=$((CRITICAL+1))
}

echo "=== SIMULATED SERVER SECURITY AUDIT ==="
echo

echo "--- ENVIRONMENT ---"
if [ -f "/.dockerenv" ]; then
  add_info "audit exécuté dans un conteneur simulant un serveur Linux"
else
  add_info "audit exécuté hors conteneur"
fi

interactive_users=$(awk -F: '$7 ~ /(bash|sh)$/ {print $1}' /etc/passwd)
add_info "utilisateurs interactifs: $interactive_users"

echo
echo "--- PASSWORD POLICY ---"
pass_max=$(grep -E '^[[:space:]]*PASS_MAX_DAYS' /etc/login.defs 2>/dev/null | awk '{print $2}')
pass_min_len=$(grep -E '^[[:space:]]*PASS_MIN_LEN' /etc/login.defs 2>/dev/null | awk '{print $2}')

if [ -n "$pass_max" ]; then
  echo "PASS_MAX_DAYS=$pass_max"
  if [ "$pass_max" -gt 365 ]; then
    add_warning "PASS_MAX_DAYS trop élevé"
  else
    add_ok "PASS_MAX_DAYS raisonnable"
  fi
else
  add_warning "PASS_MAX_DAYS non défini"
fi

if [ -n "$pass_min_len" ]; then
  echo "PASS_MIN_LEN=$pass_min_len"
  if [ "$pass_min_len" -lt 12 ]; then
    add_warning "PASS_MIN_LEN trop faible"
  else
    add_ok "PASS_MIN_LEN correct"
  fi
else
  add_warning "PASS_MIN_LEN non défini"
fi

echo
echo "--- SSH ---"
if [ -f /etc/ssh/sshd_config ]; then
  add_ok "fichier sshd_config présent"
  root_login=$(grep -E '^[[:space:]]*PermitRootLogin' /etc/ssh/sshd_config | tail -n1)
  if echo "$root_login" | grep -qi "no"; then
    add_ok "root SSH login désactivé"
  else
    add_warning "root SSH login autorisé ou non explicite"
  fi
else
  add_info "SSH non installé dans l'image"
fi

echo
echo "--- SUDO ---"
if command -v sudo >/dev/null 2>&1; then
  add_info "sudo installé"
else
  add_info "sudo non installé"
fi

echo
echo "--- PROCESSES ---"
ps aux

echo
echo "--- OPEN PORTS ---"
if command -v ss >/dev/null 2>&1; then
  ss -tulpn
else
  add_info "commande ss indisponible"
fi

echo
echo "--- FILESYSTEM PERMISSIONS ---"
for path in /var/lib/postgresql /var/log /etc/postgresql; do
  if [ -e "$path" ]; then
    ls -ld "$path"
  else
    add_info "$path absent"
  fi
done

echo
echo "--- INSTALLED PACKAGES ---"
if command -v dpkg >/dev/null 2>&1; then
  dpkg -l | head -n 40
else
  add_info "dpkg indisponible"
fi

echo
echo "--- DISK ---"
df -h

echo
echo "--- SUMMARY ---"
echo "Warnings: $WARNING"
echo "Critical: $CRITICAL"

if [ "$CRITICAL" -gt 0 ]; then
  exit 1
fi

exit 0