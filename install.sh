#!/bin/sh
# Installer for prebuilt bmd release binaries.
#
# Usage:
#   curl -fsSL https://raw.githubusercontent.com/Steven-N/bmd/main/install.sh | sh
#   BMD_VERSION=v0.1.0 sh install.sh
#   BMD_INSTALL_DIR=/usr/local/bin sh install.sh
set -eu

REPO="${BMD_REPO:-Steven-N/bmd}"
INSTALL_DIR="${BMD_INSTALL_DIR:-$HOME/.local/bin}"
VERSION="${BMD_VERSION:-latest}"

err() { printf 'bmd-install: %s\n' "$*" >&2; }
die() { err "$*"; exit 1; }

detect_target() {
  case "$(uname -sm)" in
    "Darwin arm64")  printf '%s\n' "macos-arm64" ;;
    "Linux x86_64")  printf '%s\n' "linux-x86_64" ;;
    "Linux aarch64") printf '%s\n' "linux-arm64" ;;
    *) die "unsupported platform: $(uname -sm) (supported: macOS arm64, Linux x86_64, Linux arm64)" ;;
  esac
}

resolve_version() {
  if [ "$VERSION" != "latest" ]; then
    case "$VERSION" in
      v*) printf '%s\n' "$VERSION" ;;
      *)  printf 'v%s\n' "$VERSION" ;;
    esac
    return
  fi
  latest_url=$(curl -fsSLI -o /dev/null -w '%{url_effective}' "https://github.com/${REPO}/releases/latest") \
    || die "failed to resolve latest release for ${REPO}"
  tag=${latest_url##*/}
  [ -n "$tag" ] && [ "$tag" != "releases" ] || die "no published releases found for ${REPO}"
  printf '%s\n' "$tag"
}

sha256_file() {
  if command -v sha256sum >/dev/null 2>&1; then
    sha256sum "$1" | awk '{print tolower($1)}'
  elif command -v shasum >/dev/null 2>&1; then
    shasum -a 256 "$1" | awk '{print tolower($1)}'
  else
    die "neither sha256sum nor shasum found on PATH"
  fi
}

TARGET=$(detect_target)
TAG=$(resolve_version)
ARCHIVE="bmd-${TAG}-${TARGET}.tar.gz"
BASE_URL="https://github.com/${REPO}/releases/download/${TAG}"

TMPDIR=$(mktemp -d)
trap 'rm -rf "$TMPDIR"' EXIT

printf 'Downloading bmd %s (%s)...\n' "$TAG" "$TARGET"
curl -fsSL "${BASE_URL}/${ARCHIVE}" -o "${TMPDIR}/${ARCHIVE}" \
  || die "failed to download ${BASE_URL}/${ARCHIVE}"
curl -fsSL "${BASE_URL}/SHA256SUMS.txt" -o "${TMPDIR}/SHA256SUMS.txt" \
  || die "failed to download ${BASE_URL}/SHA256SUMS.txt"

EXPECTED=$(awk -v f="$ARCHIVE" '$2 == f { print tolower($1); exit }' "${TMPDIR}/SHA256SUMS.txt")
[ -n "$EXPECTED" ] || die "checksum entry missing for ${ARCHIVE}"
ACTUAL=$(sha256_file "${TMPDIR}/${ARCHIVE}")
[ "$ACTUAL" = "$EXPECTED" ] || die "checksum mismatch for ${ARCHIVE} (expected ${EXPECTED}, got ${ACTUAL})"

tar -xzf "${TMPDIR}/${ARCHIVE}" -C "$TMPDIR" bmd
mkdir -p "$INSTALL_DIR"
install -m 755 "${TMPDIR}/bmd" "${INSTALL_DIR}/bmd"

printf 'Installed bmd %s to %s/bmd\n' "$TAG" "$INSTALL_DIR"
case ":${PATH}:" in
  *":${INSTALL_DIR}:"*) ;;
  *) printf 'Add %s to your PATH, e.g.:\n  export PATH="%s:$PATH"\n' "$INSTALL_DIR" "$INSTALL_DIR" ;;
esac
