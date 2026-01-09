#!/bin/sh

if [ ! -f /opt/etc/entware_release ]; then
  echo "Не удалось определить принадлежность данного устройства к Entware"
  exit 1
fi

found=0
opkg_repos=""

while read -r _ ARCH _; do
  if [ "$ARCH" = "aarch64-3.4" ] \
  || [ "$ARCH" = "aarch64-3.4_kn" ] \
  || [ "$ARCH" = "armv7-3.2" ] \
  || [ "$ARCH" = "mips-3.4" ] \
  || [ "$ARCH" = "mips-3.4_kn" ] \
  || [ "$ARCH" = "mipsel-3.4" ] \
  || [ "$ARCH" = "mipsel-3.4_kn" ]; then
    echo "Определена архитектура: $ARCH"
    found=1
    opkg_repos="${opkg_repos}src/gz magitrickle_${ARCH} http://bin.magitrickle.dev/packages/entware/${ARCH}
"
  fi
done <<EOF
$(/opt/bin/opkg print-architecture)
EOF

if [ "$found" -eq 0 ]; then
  echo "Не найдено поддерживаемых архитектур" >&2
  exit 1
fi

mkdir -p /opt/etc/opkg
printf "%s\n" "$opkg_repos" > /opt/etc/opkg/magitrickle.conf

echo "Репозиторий успешно добавлен!"
echo "Не забудь выполнить \"opkg update && opkg install magitrickle\"!"
