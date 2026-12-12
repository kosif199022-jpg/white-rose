#!/usr/bin/env bash
# Run only on a trusted checkout. No changes to shell startup files.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root"
install_system=0
profile=''
fennel=''
out=''
while (($#)); do
  case "$1" in
    --install-debian-tools) install_system=1; shift ;;
    --install-nadesiko) profile=${2:?absolute path to NEW npm profile}; shift 2 ;;
    --fennel) fennel=${2:?absolute path to trusted Fennel compiler}; shift 2 ;;
    --out) out=${2:?new output directory}; shift 2 ;;
    *) echo "Unknown option: $1" >&2; exit 64 ;;
  esac
done
[[ -n "$out" && ! -e "$out" && ! -L "$out" ]] || { echo 'Use --out NEW_DIRECTORY' >&2; exit 64; }
if [[ -n "$profile" ]]; then
  [[ "$profile" = /* && ! -e "$profile" && ! -L "$profile" ]] || exit 64
  node -e 'if (+process.versions.node.split(".")[0] < 22) process.exit(1)'
  command -v npm >/dev/null
fi
if [[ -n "$fennel" ]]; then
  [[ "$fennel" = /* && -f "$fennel" ]] || exit 64
  export WHITE_ROSE_FENNEL_COMPILER="$fennel"
  python3 -c 'from white_rose.language_layers import _fennel_profile; _fennel_profile()'
fi
if ((install_system)); then
  # Host package manager retains its own confirmation step.
  sudo apt-get install golang-go ruby rustc gcc lua5.4
  if [[ -x /usr/lib/go/bin/go ]]; then export WHITE_ROSE_GO=/usr/lib/go/bin/go; fi
fi
if [[ -n "$profile" ]]; then
  mkdir -m 700 -- "$profile"
  cp runtime_profiles/nadesiko/package{,-lock}.json "$profile/"
  (cd "$profile" && npm ci --ignore-scripts --no-audit --no-fund)
  export WHITE_ROSE_NADESIKO_ROOT="$profile"
fi
exec python3 -m white_rose.language_pack "$out" --languages go ruby rust fennel nadesiko
