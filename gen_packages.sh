#!/bin/bash

WORKDIR=$(pwd)

PAGESDIR="$WORKDIR/public"
PACKAGESDIR="$PAGESDIR/packages"
ENTWAREDIR="$PACKAGESDIR/entware"

download_latest_release() {
  GITLAB_HOST="$1"
  PROJECT_ID="$2"
  ASSET_LINKS=$(curl -s "$GITLAB_HOST/api/v4/projects/$PROJECT_ID/releases" | jq '.[0].assets.links[].direct_asset_url')
  for link in $ASSET_LINKS; do
      curl -LO "$link"
  done
}

# Download packages
DOWNLOADDIR=$(mktemp -d)
cd $DOWNLOADDIR
download_latest_release "https://gitlab.com" 69165954

# Move packages to their architecture
for ipk in $DOWNLOADDIR/*.ipk; do
  cd $(mktemp -d)
  tar -xf "$ipk"
  mkdir -p control
  tar -xf control.tar.* -C control
  arch=$(grep '^Architecture:' control/control | awk '{print $2}')
  dest="$PACKAGESDIR/$arch"
  mkdir -p "$dest"
  mv "$ipk" "$dest/"
done

# Generate Packages files
for arch in $ENTWAREDIR/*; do
  [[ ! -d $arch ]] && continue
  cd $arch
  opkg-make-index . > Packages
  gzip -k Packages
done
