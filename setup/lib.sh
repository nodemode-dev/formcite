#!/usr/bin/env bash
FORMCITE_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export FORMCITE_ROOT
fc_say() { printf '[formcite] %s\n' "$*"; }
fc_die() { printf '[formcite] error: %s\n' "$*" >&2; exit 1; }
fc_venv() {
  local act="$FORMCITE_ROOT/backend/venv/bin/activate"
  [ -f "$act" ] || act="$FORMCITE_ROOT/backend/venv/Scripts/activate"
  [ -f "$act" ] || fc_die "backend venv missing, run ./formcite install"
  # shellcheck disable=SC1090
  source "$act"
}
fc_os() {
  case "$(uname -s 2>/dev/null)" in
    Darwin) echo macos ;;
    Linux) echo linux ;;
    MINGW*|MSYS*|CYGWIN*) echo windows ;;
    *) echo unknown ;;
  esac
}
fc_python() {
  local c
  for c in python3 python3.14 python3.13 python3.12; do
    if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 12) else 1)' 2>/dev/null; then
      echo "$c"
      return 0
    fi
  done
  return 1
}
fc_launch_code() {
  LC_ALL=C tr -dc 'a-z0-9' < /dev/urandom | head -c 24
}
fc_rust_env() {
  [ -d "$HOME/.cargo/bin" ] && PATH="$HOME/.cargo/bin:$PATH"
  export PATH
  unset RUSTC RUSTC_WORKSPACE_WRAPPER RUSTFLAGS CARGO_ENCODED_RUSTFLAGS CARGO_BUILD_RUSTFLAGS CARGO_BUILD_TARGET CARGO_TARGET_DIR CARGO_BUILD_TARGET_DIR CARGO_BUILD_RUSTC
  export RUSTC_WRAPPER="" CARGO_BUILD_RUSTC_WRAPPER=""
  if command -v rustup >/dev/null 2>&1 && rustup toolchain list 2>/dev/null | grep -q '^stable'; then
    export RUSTUP_TOOLCHAIN="${FORMCITE_RUST_TOOLCHAIN:-stable}"
  fi
}
fc_rust_fresh() {
  local target="${CARGO_TARGET_DIR:-$FORMCITE_ROOT/src-tauri/target}" now
  now="$(rustc -vV 2>/dev/null | tr '\n' ' ')"
  if [ -d "$target/release" ] && [ "$(cat "$target/.formcite-rustc" 2>/dev/null)" != "$now" ]; then
    fc_say "the Rust compiler differs from the one that built $target; cleaning it"
    ( cd "$FORMCITE_ROOT/src-tauri" && cargo clean )
  fi
  mkdir -p "$target"
  printf '%s' "$now" > "$target/.formcite-rustc"
}
