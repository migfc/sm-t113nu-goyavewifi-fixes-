#!/bin/bash
# ============================================
# FUNÇÕES AUXILIARES DE ADB
# ============================================

# Verifica se ADB está instalado
check_adb_installed() {
    if ! command -v adb &> /dev/null; then
        log_error "ADB não encontrado. Instale Android SDK Platform Tools."
        exit 1
    fi
}

# Verifica conexão ADB (USB ou Wi-Fi)
get_connected_device() {
    log_info "Verificando conexão ADB..."
    
    check_adb_installed
    
    local devices_output
    devices_output=$(adb devices 2>/dev/null)
    
    local device_count
    device_count=$(echo "$devices_output" | grep -c "device$" || true)
    
    if [[ "$device_count" -eq 0 ]]; then
        log "Nenhum dispositivo ADB conectado."
        echo ""
        echo "Tentativas automáticas:"
        echo "  1. USB: Conecte o tablet via cabo USB e garanta permissão."
        echo "  2. Wi-Fi: Use 'adb connect <IP>:5555'"
        echo ""
        echo "Pressione ENTER após conectar o dispositivo..."
        read -r
        
        devices_output=$(adb devices 2>/dev/null)
        device_count=$(echo "$devices_output" | grep -c "device$" || true)
        
        if [[ "$device_count" -eq 0 ]]; then
            log_error "Ainda não há dispositivo conectado. Abortando."
            exit 1
        fi
    fi
    
    log_success "Dispositivo(s) encontrado(s):"
    echo "$devices_output" | grep "device$"
    
    # Identifica conexão USB ou TCP
    if echo "$devices_output" | grep -q "tcp:"; then
        log_info "Conexão detectada via Wi-Fi (TCP)."
    elif echo "$devices_output" | grep -q ":"; then
        log_info "Conexão detectada via USB."
    fi
    
    return 0
}

# Ativa ADB root
enable_adb_root() {
    log_info "Ativando ADB root..."
    adb root 2>/dev/null || log "ADB root já ativo ou não suportado (continuando...)"
    sleep 2
    
    if adb shell "whoami" 2>/dev/null | grep -q "root"; then
        log_info "Root ADB ativo."
    else
        log_warning "Aviso: Root ADB não disponível. Algumas operações podem falhar."
    fi
}

# Remonta sistema em modo RW
remount_system() {
    log_info "Remontando /system em modo RW..."
    adb remount 2>/dev/null || {
        log "Remount falhou, tentando setenforce 0..."
        adb shell "su -c 'setenforce 0'" 2>/dev/null || log "Permissões de root podem ser limitadas"
    }
}

# Executa comando shell no dispositivo
run_cmd() {
    local cmd="$1"
    adb shell "$cmd" 2>/dev/null || true
}