#!/bin/bash
# PinGRUB - instala o tema no GRUB.
# Uso: sudo ./instalar.sh [--4k]
set -euo pipefail
[ "$(id -u)" = 0 ] || exec sudo "$0" "$@"
AQUI="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
VAR=1080p; RES=1920x1080
for a in "$@"; do case "$a" in
  --4k) VAR=4k; RES=3840x2160 ;;
  *) echo "Uso: $0 [--4k]" >&2; exit 2 ;;
esac; done
DEST=/boot/grub/themes/pingrub
BKP=/var/backups/pingrub; mkdir -p "$BKP"
[ -f "$BKP/grub.cfg.original" ] || cp -p /boot/grub/grub.cfg "$BKP/grub.cfg.original"
ANT="$(mktemp -d "$BKP/anterior.XXXXXX")"               # copia completa do estado atual
for f in "$DEST" /etc/grub.d/99_pingrub /etc/default/grub.d/pingrub.cfg /boot/grub/grub.cfg; do
  if [ -e "$f" ]; then cp -a "$f" "$ANT/"; fi
done
desfaz() {
  trap - ERR; set +e
  echo "ERRO: desfazendo e voltando ao menu anterior (copia em $ANT)." >&2
  rm -rf "${DEST:?}" "${DEST:?}.novo"
  rm -f /etc/grub.d/99_pingrub /etc/default/grub.d/pingrub.cfg
  [ -e "$ANT/pingrub" ] && cp -a "$ANT/pingrub" "$DEST"
  [ -e "$ANT/99_pingrub" ] && cp -a "$ANT/99_pingrub" /etc/grub.d/
  [ -e "$ANT/pingrub.cfg" ] && cp -a "$ANT/pingrub.cfg" /etc/default/grub.d/
  cp -a "$ANT/grub.cfg" /boot/grub/grub.cfg
  exit 1
}
trap desfaz ERR

python3 -c 'import PIL' 2>/dev/null || apt-get install -y python3-pil

rm -rf "${DEST:?}.novo"; mkdir -p "$DEST.novo"
cp -r "$AQUI/tema/pingrub-$VAR/." "$DEST.novo/"
chown -R root:root "$DEST.novo"; chmod -R u=rwX,go=rX "$DEST.novo"
rm -rf "${DEST:?}"; mv "$DEST.novo" "$DEST"
install -o root -g root -m 755 "$AQUI/src/99_pingrub" /etc/grub.d/99_pingrub

# Arquivo proprio: /etc/default/grub nao e alterado.
cat > /etc/default/grub.d/pingrub.cfg <<CFG
GRUB_THEME="$DEST/theme.txt"
GRUB_GFXMODE="$RES,auto"
GRUB_TIMEOUT_STYLE=menu
GRUB_TIMEOUT=10
GRUB_DISABLE_OS_PROBER=false
CFG

if ! update-grub || ! grub-script-check /boot/grub/grub.cfg; then
  desfaz
fi
trap - ERR
rm -rf "${ANT:?}"                                       # deu certo: a copia temporaria nao e mais necessaria
echo; echo "Itens do menu:"
grep -E '^(menuentry|submenu)' /boot/grub/grub.cfg | sed -E "s/^[a-z]+ '([^']*)'.*/  - \1/"
grep -q theme-hd.txt /boot/grub/grub.cfg && echo "PinGRUB instalado em alta definicao ($RES)." \
  || echo "Instalado, mas com o tema basico (veja os avisos acima)."
