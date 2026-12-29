#!/bin/bash
# ============================================
# FUNÇÕES DE LOGGING E SAÍDA
# ============================================

# Mensagens de log com timestamp
log() {
    local level="DEBUG"
    local timestamp
    timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    echo "[$timestamp] [$level] $1"
}

log_info() {
    local timestamp
    timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    echo -e "${BLUE}[$timestamp] [INFO]${NC} $1"
}

log_success() {
    local timestamp
    timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    echo -e "${GREEN}[$timestamp] [SUCCESS]${NC} $1"
}

log_warning() {
    local timestamp
    timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    echo -e "${YELLOW}[$timestamp] [WARNING]${NC} $1"
}

log_error() {
    local timestamp
    timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    echo -e "${RED}[$timestamp] [ERROR]${NC} $1" >&2
}

# Banner de início
print_banner() {
    cat << EOF
========================================
  DIAGNÓSTICO Wi-Fi Direct (P2P)
  Samsung Galaxy Tab E 7.0 Wi-Fi
  SM-T113NU / SC8830 / Android 7.1
========================================

Modo: Execução automática
Duração: ${CAPTURE_DURATION:-$DEFAULT_CAPTURE_DURATION} segundos

EOF
}

# Banner de resumo
print_summary() {
    echo ""
    echo "=========================================="
    echo "  RESUMO"
    echo "=========================================="
    echo "Logs salvos em: $LOG_DIR"
    echo "  - $DEBUG_LOG"
    echo "  - $DMESG_LOG"
    echo "  - $CONFIG_LOG_DIR/"
    echo ""
    echo "Analise os logs para identificar:"
    echo "  1. AVC denied (SELinux)"
    echo "  2. Erros de inicialização wpa_supplicant"
    echo "  3. Status das interfaces P2P"
    echo "  4. Mensagens de kernel wlan/p2p"
    echo "=========================================="
}