#!/bin/bash
# Remove o PinGRUB e volta ao menu padrao do Ubuntu.
set -euo pipefail
[ "$(id -u)" = 0 ] || exec sudo "$0" "$@"
rm -f /etc/grub.d/99_pingrub /etc/default/grub.d/pingrub.cfg
update-grub
rm -rf /boot/grub/themes/pingrub
echo "PinGRUB removido."
