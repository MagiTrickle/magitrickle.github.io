#!/bin/bash

WORK_DIR=$(pwd)

PAGES_DIR="$WORK_DIR/public"
PACKAGES_DIR="$PAGES_DIR/packages"
ENTWARE_DIR="$PACKAGES_DIR/entware"
OPENWRT_IPK_DIR="$PACKAGES_DIR/openwrt/snapshots-ipk"
OPENWRT_APK_DIR="$PACKAGES_DIR/openwrt/snapshots-apk"

download_latest_release() {
  GITLAB_HOST="$1"
  PROJECT_ID="$2"
  ASSET_LINKS=$(curl -s "$GITLAB_HOST/api/v4/projects/$PROJECT_ID/releases" | jq '.[0].assets.links[].direct_asset_url')
  for link in $ASSET_LINKS; do
      link=$(echo $link | jq -r)
      curl -LO "$link"
  done
}

# Download packages
DOWNLOAD_DIR=$(mktemp -d)
cd $DOWNLOAD_DIR
download_latest_release "https://gitlab.com" 69165954

#
# Entware
#

# Move packages to their architecture
for ipk in $DOWNLOAD_DIR/*_entware_*.ipk; do
  cd $(mktemp -d)
  tar -xf "$ipk"
  mkdir -p control
  tar -xf control.tar.* -C control
  arch=$(grep '^Architecture:' control/control | awk '{print $2}')
  dest="$ENTWARE_DIR/$arch"
  mkdir -p "$dest"
  mv "$ipk" "$dest/"
done

# Generate Packages files
for arch in $ENTWARE_DIR/*/; do
  [[ ! -d $arch ]] && continue
  cd "$arch"
  opkg-make-index . > Packages
  gzip -9nc Packages > Packages.gz
done

#
# OpenWRT
#

# Move packages to their architecture
for ipk in $DOWNLOAD_DIR/*_openwrt_*.ipk; do
  cd $(mktemp -d)
  tar -xf "$ipk"
  mkdir -p control
  tar -xf control.tar.* -C control
  arch=$(grep '^Architecture:' control/control | awk '{print $2}')
  dest="$OPENWRT_IPK_DIR/$arch"
  mkdir -p "$dest"
  mv "$ipk" "$dest/"
done

# Generate Packages files
for arch in $OPENWRT_IPK_DIR/*/; do
  [[ ! -d $arch ]] && continue
  cd "$arch"
  opkg-make-index . > Packages
  gzip -9nc Packages > Packages.gz
done
