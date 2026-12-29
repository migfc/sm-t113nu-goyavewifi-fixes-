#!/bin/bash
# ============================================
# DIAGNÓSTICO Wi-Fi Direct (P2P) - ENTRADA PRINCIPAL
# Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU)
# ============================================
# Este script é o ponto de entrada e delega
# a execução para o módulo principal.
#
# Uso:
#   ./debug_wifi_p2p.sh              # Duração padrão (15s)
#   ./debug_wifi_p2p.sh 30           # Duração personalizada (30s)
# ============================================

set -e

# Resolve o path absoluto do script
SCRIPT_PATH="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Chama o script principal
exec "$SCRIPT_PATH/wifi_p2p/main.sh" "$@"