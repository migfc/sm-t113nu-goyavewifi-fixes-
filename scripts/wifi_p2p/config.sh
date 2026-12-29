#!/bin/bash
# shellcheck disable=SC2034
# ============================================
# CONFIGURAÇÕES DO DIAGNÓSTICO P2P
# ============================================
# Este arquivo define variáveis globais usadas por outros módulos
# Exportadas para uso pelos scripts sourced
# ============================================

# Diretórios do projeto
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export SCRIPT_DIR

PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
export PROJECT_ROOT

export LOG_DIR="$PROJECT_ROOT/logs"
export CONFIG_LOG_DIR="$LOG_DIR/wifi_configs"
export DEBUG_LOG="$LOG_DIR/wifi_p2p_debug.log"
export DMESG_LOG="$LOG_DIR/dmesg_wifi_p2p.log"

# P2P device names (podem variar dependendo do driver)
export P2P_DEVICES=("p2p0" "p2p-dev-wlan0" "p2p-wlan0-0")

# Tempo padrão de captura em segundos
export DEFAULT_CAPTURE_DURATION=15

# Cores para output (se o terminal suportar)
if [[ -t 1 ]]; then
    export RED='\033[0;31m'
    export GREEN='\033[0;32m'
    export YELLOW='\033[1;33m'
    export BLUE='\033[0;34m'
    export NC='\033[0m' # No Color
else
    export RED=''
    export GREEN=''
    export YELLOW=''
    export BLUE=''
    export NC=''
fi