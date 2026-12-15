#!/usr/bin/env bash
# Installs tools that have no dev container feature. The generated Codespaces
# configurations run it when a codespace is created, for example:
#
#   bash .devcontainer/install-tools.sh --apt zip,uuid-runtime go-sqlcmd databricks-cli
#
# Downloads are pinned to a version and checked against a SHA-256 checksum.
set -euo pipefail

GO_SQLCMD_VERSION=1.11.0
GO_SQLCMD_SHA256=2e41111d2e00782d50b9f8887bf603890af1e85e308708703e4ce27dc3c410e7
DATABRICKS_CLI_VERSION=1.31.0
DATABRICKS_CLI_SHA256=cc33ba2243521c1be27996134b83e2ec974de11d45221c91a5b8af2f7a1e9fcf

packages=()
tools=()
while (($#)); do
  case "$1" in
    --apt)
      IFS=, read -ra packages <<<"${2:?--apt needs a comma-separated package list}"
      shift 2
      ;;
    go-sqlcmd | databricks-cli)
      tools+=("$1")
      shift
      ;;
    *)
      echo "install-tools.sh: unknown option or tool: $1" >&2
      exit 2
      ;;
  esac
done

if ((${#tools[@]})); then
  if [[ "$(uname -m)" != x86_64 ]]; then
    echo "install-tools.sh: ${tools[*]} downloads are only available here for x86_64" >&2
    exit 1
  fi
  command -v bzip2 >/dev/null || packages+=(bzip2)
  command -v unzip >/dev/null || packages+=(unzip)
fi

if ((${#packages[@]})); then
  sudo apt-get update -qq
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends "${packages[@]}"
fi

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

fetch() {
  local url="$1" sha256="$2" file="$tmp/$3"
  curl -fsSL --retry 3 -o "$file" "$url"
  if ! echo "$sha256  $file" | sha256sum --check --status; then
    echo "install-tools.sh: checksum mismatch for $url" >&2
    exit 1
  fi
}

for tool in "${tools[@]}"; do
  case "$tool" in
    go-sqlcmd)
      fetch "https://github.com/microsoft/go-sqlcmd/releases/download/v${GO_SQLCMD_VERSION}/sqlcmd-linux-amd64.tar.bz2" \
        "$GO_SQLCMD_SHA256" sqlcmd.tar.bz2
      sudo tar -xjf "$tmp/sqlcmd.tar.bz2" -C /usr/local/bin sqlcmd
      ;;
    databricks-cli)
      fetch "https://github.com/databricks/cli/releases/download/v${DATABRICKS_CLI_VERSION}/databricks_cli_${DATABRICKS_CLI_VERSION}_linux_amd64.zip" \
        "$DATABRICKS_CLI_SHA256" databricks.zip
      sudo unzip -q -o "$tmp/databricks.zip" databricks -d /usr/local/bin
      ;;
  esac
done
