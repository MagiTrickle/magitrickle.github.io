#!/bin/bash

WORK_DIR=$(pwd)

if [ -z "${BUILD_KEY}" ]; then
  BUILD_KEY="${WORK_DIR}/key-build"
fi
if [ -z "${BUILD_KEY_APK_SEC}" ]; then
  BUILD_KEY_APK_SEC="${WORK_DIR}/private-key.pem"
fi
PAGES_DIR="${WORK_DIR}/public"
PACKAGES_DIR="${PAGES_DIR}/packages"
ENTWARE_DIR="${PACKAGES_DIR}/entware"
OPENWRT_IPK_DIR="${PACKAGES_DIR}/openwrt/snapshots-ipk"
OPENWRT_APK_DIR="${PACKAGES_DIR}/openwrt/snapshots-apk"

download_latest_release() {
  local gitlab_host="${1}"
  local project_id="${2}"
  while IFS= read -r link; do
    curl -LO "${link}"
  done < <(curl -s "${gitlab_host}/api/v4/projects/${project_id}/releases" | jq -r '.[0].assets.links[].direct_asset_url')
}

# Download packages
DOWNLOAD_DIR=$(mktemp -d)
cd "${DOWNLOAD_DIR}" || exit 1
download_latest_release "https://gitlab.com" 69165954

#
# Entware
#

# Move packages to their architecture
for ipk in "${DOWNLOAD_DIR}"/*_entware_*.ipk; do
  cd "$(mktemp -d)" || exit 1
  tar -xf "${ipk}"
  mkdir -p control
  tar -xf control.tar.* -C control
  arch=$(grep '^Architecture:' control/control | awk '{print $2}')
  dest="${ENTWARE_DIR}/${arch}"
  mkdir -p "${dest}"
  mv "${ipk}" "${dest}/"
done

# Generate Packages files
for arch in "${ENTWARE_DIR}"/*/; do
  [[ ! -d "${arch}" ]] && continue
  cd "${arch}" || continue
  opkg-make-index . > Packages
  gzip -9nc Packages > Packages.gz
done

#
# OpenWRT
#

# Move packages to their architecture
for ipk in "${DOWNLOAD_DIR}"/*_openwrt_*.ipk; do
  cd "$(mktemp -d)" || exit 1
  tar -xf "${ipk}"
  mkdir -p control
  tar -xf control.tar.* -C control
  arch=$(grep '^Architecture:' control/control | awk '{print $2}')
  dest="${OPENWRT_IPK_DIR}/${arch}"
  mkdir -p "${dest}"
  mv "${ipk}" "${dest}/"
done

for apk in "${DOWNLOAD_DIR}"/*_openwrt_*.apk; do
  adbdump=$(apk --allow-untrusted adbdump "${apk}")
  arch=$(grep '^  arch:' <<< "${adbdump}" | head -1 | awk '{print $2}')
  name=$(grep '^  name:' <<< "${adbdump}" | head -1 | awk '{print $2}')
  version=$(grep '^  version:' <<< "${adbdump}" | head -1 | awk '{print $2}')
  dest="${OPENWRT_APK_DIR}/${arch}"
  mkdir -p "${dest}"
  mv "${apk}" "${dest}/${name}-${version}.apk"
done

# Generating sign keys
if [ ! -s "${BUILD_KEY}" ]; then
  python3 "${WORK_DIR}/usign.py" -G -s "${BUILD_KEY}" -p "${BUILD_KEY}.pub" -c "MagiTrickle key"
fi

if [ ! -s "${BUILD_KEY_APK_SEC}" ]; then
  openssl ecparam -name prime256v1 -genkey -noout -out "${BUILD_KEY_APK_SEC}"
fi

# Generate Packages files
for arch in "${OPENWRT_IPK_DIR}"/*/; do
  [[ ! -d "${arch}" ]] && continue
  cd "${arch}" || continue
  opkg-make-index . > Packages

  # Applying padding in "Packages" to workaround usign SHA-512 bug!
  case $(( (64 + $(stat -L -c%s Packages)) % 128 )) in
    110|111)
      printf '\n\n' >> Packages
      ;;
  esac

  gzip -9nc Packages > Packages.gz
  python3 "${WORK_DIR}/usign.py" -S -m Packages -s "${BUILD_KEY}"
done

for arch in "${OPENWRT_APK_DIR}"/*/; do
  [[ ! -d "${arch}" ]] && continue
  cd "${arch}" || continue
  apk --allow-untrusted mkndx --root . --sign "${BUILD_KEY_APK_SEC}" --output packages.adb ./*.apk
done
