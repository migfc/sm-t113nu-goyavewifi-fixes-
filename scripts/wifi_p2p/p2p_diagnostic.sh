#!/bin/bash
# ============================================
# DIAGNÓSTICO E ANÁLISE P2P
# ============================================

# Preparar captura (limpar logs e reiniciar serviços)
prepare_capture() {
    log_info "Limpando buffers de log..."
    
    echo ""
    echo "=========================================="
    echo "  AGUARDE: Abra as Configurações >"
    echo "  Wi-Fi > Avançado > Wi-Fi Direct no"
    echo "  tablet para ativar a busca P2P."
    echo "=========================================="
    echo ""
    
    # Limpa buffers
    log "Limpando logcat..."
    adb logcat -c
    
    log "Limpando dmesg..."
    adb shell "su -c 'dmesg > /dev/null'" 2>/dev/null || true
    
    # Reinicia wpa_supplicant para garantir estado limpo
    log_info "Reiniciando serviços Wi-Fi para estado base..."
    adb shell "su -c 'stop wpa_supplicant'" 2>/dev/null || true
    adb shell "su -c 'stop netd'" 2>/dev/null || true
    sleep 2
    adb shell "su -c 'start netd'" 2>/dev/null || true
    adb shell "su -c 'start wpa_supplicant'" 2>/dev/null || true
    sleep 3
}

# Capturar logs durante operação
capture_logs() {
    local duration="${1:-$DEFAULT_CAPTURE_DURATION}"
    log_info "Iniciando captura de logs por $duration segundos..."
    
    # Captura logcat filtrado
    echo "Capturando logcat ($duration s)..."
    
    # Tenta usar timeout, senão usa logcat -d
    if command -v timeout &> /dev/null; then
        timeout "$duration" adb logcat -v threadtime -b main -b system \
            "WifiP2pService:*" "wpa_supplicant:*" "WifiNative:*" \
            "netd:*" "CommandListener:*" "avc:*" "*" > "$DEBUG_LOG" 2>/dev/null || true
    else
        # Aguarda o tempo especificado e depois captura
        (
            sleep "$duration"
            adb logcat -d -v threadtime -b main -b system \
                "WifiP2pService:*" "wpa_supplicant:*" "WifiNative:*" \
                "netd:*" "CommandListener:*" "avc:*" "*" >> "$DEBUG_LOG" 2>/dev/null || true
        ) &
        log "Aguardando $duration segundos... (pressione CTRL+C para cancelar)"
        sleep "$duration"
    fi
    
    # Captura dmesg
    log "Capturando dmesg..."
    adb shell "dmesg" > "$DMESG_LOG" 2>/dev/null || adb shell dmesg > "$DMESG_LOG" 2>/dev/null || true
    
    # Captura logs adicionais
    adb shell "logcat -d -v threadtime -b events" >> "$DEBUG_LOG" 2>/dev/null || true
    adb shell "logcat -d -v threadtime -b radio" >> "$DEBUG_LOG" 2>/dev/null || true
}

# Análise final dos logs
final_analysis() {
    log_info "Gerando análise final..."
    
    echo ""
    {
        echo ""
        echo "=========================================="
        echo "  ANÁLISE AUTOMÁTICA"
        echo "=========================================="
        echo "Timestamp: $(date -u '+%Y-%m-%d %H:%M:%S UTC')"
        echo ""
    } >> "$DEBUG_LOG"
    
    # Verificar erros críticos
    echo "=== POSSÍVEIS AVC DENIED ===" >> "$DEBUG_LOG"
    grep -i "avc: denied" "$DEBUG_LOG" 2>/dev/null || echo "Nenhum AVC denied encontrado" >> "$DEBUG_LOG"
    
    echo "" >> "$DEBUG_LOG"
    echo "=== STATUS DE INTERFACES P2P ===" >> "$DEBUG_LOG"
    for dev in "${P2P_DEVICES[@]}"; do
        if adb shell "ip link show $dev 2>/dev/null | grep -q UP" 2>/dev/null; then
            echo "Interface $dev: UP" >> "$DEBUG_LOG"
        else
            echo "Interface $dev: DOWN ou não existe" >> "$DEBUG_LOG"
        fi
    done
    
    echo "" >> "$DEBUG_LOG"
    echo "=== PROCESSOS WIFI ATIVOS ===" >> "$DEBUG_LOG"
    adb shell "ps | grep -E '(wpa|wifi|netd)'" >> "$DEBUG_LOG" 2>/dev/null || true
    
    echo "" >> "$DEBUG_LOG"
    echo "=== ESTADO DO KERNEL (wifi/p2p) ===" >> "$DEBUG_LOG"
    adb shell dmesg 2>/dev/null | grep -iE "(wlan|p2p|cfg80211|sprdwl|bcmdhd)" >> "$DEBUG_LOG" 2>/dev/null || true
    
    log_success "Diagnóstico concluído!"
    print_summary
}