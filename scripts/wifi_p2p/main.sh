#!/bin/bash
# shellcheck disable=SC1091
# ============================================
# DIAGNÓSTICO Wi-Fi Direct (P2P) - ORQUESTRADOR PRINCIPAL
# Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU)
# ============================================
# Hardware: Spreadtrum SC8830 / Kernel Linux 3.10.17 / Android 7.1 Nougat
#
# Uso:
#   ./main.sh              # Duração padrão (15s)
#   ./main.sh 30           # Duração personalizada (30s)
#
# Funcionalidades:
#   - Detecção automática de conexão ADB (USB ou Wi-Fi)
#   - Ativação automática de root
#   - Captura de logs e configurações
#   - Análise automática de problemas
# ============================================

set -e

# ============================================
# CARREGAR MÓDULOS
# ============================================

# Resolve o path absoluto do diretório scripts
SCRIPT_PATH="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Carrega configurações
source "$SCRIPT_PATH/config.sh"
source "$SCRIPT_PATH/logger.sh"
source "$SCRIPT_PATH/adb_helper.sh"
source "$SCRIPT_PATH/wifi_capture.sh"
source "$SCRIPT_PATH/p2p_diagnostic.sh"

# ============================================
# FUNÇÃO PRINCIPAL
# ============================================

main() {
    # Configura duração da captura
    CAPTURE_DURATION="${1:-$DEFAULT_CAPTURE_DURATION}"
    
    # Exibir banner
    print_banner
    
    # ========================================
    # FASE 1: VERIFICAÇÃO DE CONEXÃO
    # ========================================
    
    get_connected_device
    
    # ========================================
    # FASE 2: PREPARAÇÃO DO ENVIRONMENT
    # ========================================
    
    enable_adb_root
    remount_system
    create_directories
    
    # ========================================
    # FASE 3: CAPTURA DE DADOS INICIAIS
    # ========================================
    
    capture_initial_state
    copy_wifi_configs
    
    # ========================================
    # FASE 4: PREPARAÇÃO PARA CAPTURA
    # ========================================
    
    prepare_capture
    
    # ========================================
    # FASE 5: CAPTURA DE LOGS
    # ========================================
    
    capture_logs "$CAPTURE_DURATION"
    
    # ========================================
    # FASE 6: ANÁLISE E RESUMO
    # ========================================
    
    final_analysis
}

# Executar
main "$@"