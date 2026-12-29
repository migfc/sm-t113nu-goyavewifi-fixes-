#!/bin/bash
# ============================================
# CAPTAÇÃO DE DADOS DE WIFI E P2P
# ============================================

# Criar diretórios de logs
create_directories() {
    log_info "Criando diretórios de logs..."
    mkdir -p "$CONFIG_LOG_DIR"
    mkdir -p "$LOG_DIR"
}

# Capturar estado inicial do sistema
capture_initial_state() {
    log_info "Capturando estado inicial das interfaces de rede..."
    
    echo "=== ESTADO INICIAL DO SISTEMA ===" > "$DEBUG_LOG"
    {
        echo "Timestamp: $(date -u '+%Y-%m-%d %H:%M:%S UTC')"
        echo ""
    } >> "$DEBUG_LOG"
    
    # Informações da conexão ADB
    echo "=== INFORMAÇÕES ADB ===" >> "$DEBUG_LOG"
    adb shell "getprop ro.build.fingerprint" >> "$DEBUG_LOG" 2>&1 || true
    adb shell "getprop ro.build.version.release" >> "$DEBUG_LOG" 2>&1 || true
    adb shell "getprop ro.product.device" >> "$DEBUG_LOG" 2>&1 || true
    adb shell "uname -a" >> "$DEBUG_LOG" 2>&1 || true
    echo "" >> "$DEBUG_LOG"
    
    # Estado das interfaces de rede
    echo "=== INTERFACES DE REDE (ip addr) ===" >> "$DEBUG_LOG"
    adb shell "ip addr" >> "$DEBUG_LOG" 2>&1 || true
    echo "" >> "$DEBUG_LOG"
    
    # Estado das interfaces wireless
    echo "=== INTERFACES WIRELESS (iw dev) ===" >> "$DEBUG_LOG"
    adb shell "iw dev 2>/dev/null" >> "$DEBUG_LOG" 2>&1 || \
    adb shell "iwconfig 2>/dev/null" >> "$DEBUG_LOG" 2>/dev/null || true
    echo "" >> "$DEBUG_LOG"
    
    # Informações wireless
    echo "=== INFORMAÇÕES WIRELESS (iw list) ===" >> "$DEBUG_LOG"
    adb shell "iw list 2>/dev/null" >> "$DEBUG_LOG" 2>&1 || true
    echo "" >> "$DEBUG_LOG"
    
    # Estado do wpa_supplicant
    echo "=== ESTADO WPA Supplicant ===" >> "$DEBUG_LOG"
    adb shell "su -c 'am broadcast -a com.android.server.WifiManager --ez show_enabled true' 2>/dev/null" >> "$DEBUG_LOG" || true
    adb shell "ps | grep wpa" >> "$DEBUG_LOG" 2>&1 || true
    echo "" >> "$DEBUG_LOG"
    
    # Status do serviço Wi-Fi
    echo "=== STATUS DO SERVIÇO WIFI ===" >> "$DEBUG_LOG"
    adb shell "dumpsys wifi 2>/dev/null" >> "$DEBUG_LOG" || true
    echo "" >> "$DEBUG_LOG"
}

# Copiar arquivos de configuração
copy_wifi_configs() {
    log_info "Copiando arquivos de configuração Wi-Fi..."
    
    echo "Copiando de /system/etc/wifi/..."
    if adb shell "test -d /system/etc/wifi" 2>/dev/null; then
        adb shell "ls -la /system/etc/wifi/" 2>/dev/null | while read -r line; do
            echo "$line" >> "$CONFIG_LOG_DIR/system_etc_wifi_ls.txt"
        done
    fi
    
    # Arquivos de configuração específicos
    local config_files=(
        "/system/etc/wifi/wpa_supplicant.conf"
        "/system/etc/wifi/wpa_supplicant_overlay.conf"
        "/system/etc/wifi/p2p_supplicant_overlay.conf"
        "/system/etc/wifi/WCNSS_wlan.conf"
        "/system/etc/wifi/hostapd.conf"
        "/data/misc/wifi/wpa_supplicant.conf"
        "/data/misc/wifi/p2p_supplicant.conf"
        "/data/misc/wifi/wifi.interface"
    )
    
    for config in "${config_files[@]}"; do
        local filename
        filename=$(basename "$config")
        if adb shell "test -f '$config'" 2>/dev/null; then
            log "Extraindo $config..."
            adb shell "su -c 'cat '$config" > "$CONFIG_LOG_DIR/$filename" 2>/dev/null || \
            adb pull "$config" "$CONFIG_LOG_DIR/$filename" 2>/dev/null || \
            log "Não foi possível extrair $config"
        else
            log "Arquivo não existe: $config"
        fi
    done
    
    # Logs do serviço
    echo "" >> "$DEBUG_LOG"
    echo "=== LOGS DE CONFIGURAÇÃO EM /data/misc/wifi ===" >> "$DEBUG_LOG"
    adb shell "su -c 'ls -laR /data/misc/wifi/'" 2>/dev/null >> "$DEBUG_LOG" || true
    
    # SELinux contexts
    echo "" >> "$DEBUG_LOG"
    echo "=== CONTEXTOS SElinux PARA WIFI ===" >> "$DEBUG_LOG"
    adb shell "ls -laZ /system/etc/wifi/ 2>/dev/null" >> "$DEBUG_LOG" || true
    adb shell "ls -laZ /data/misc/wifi/ 2>/dev/null" >> "$DEBUG_LOG" || true
    
    # Estado do SELinux
    echo "" >> "$DEBUG_LOG"
    echo "=== STATUS SElinux ===" >> "$DEBUG_LOG"
    adb shell "getenforce" >> "$DEBUG_LOG" 2>&1 || true
}