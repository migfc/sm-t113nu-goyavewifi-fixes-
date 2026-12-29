#!/bin/bash
# ============================================
# EXTRAÇÃO DO ESTADO ATUAL DO TABLET
# Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU)
# ============================================
# Script para extrair arquivos de configuração
# do tablet conectado via ADB
# ============================================

set -e

# ============================================
# CONFIGURAÇÕES
# ============================================
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
TABLET_DUMP="$PROJECT_ROOT/logs/tablet_dump"

# Cores
if [[ -t 1 ]]; then
    RED='\033[0;31m'
    GREEN='\033[0;32m'
    YELLOW='\033[1;33m'
    BLUE='\033[0;34m'
    NC='\033[0m'
else
    RED=''
    GREEN=''
    YELLOW=''
    BLUE=''
    NC=''
fi

# ============================================
# FUNÇÕES DE LOG
# ============================================
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

log_step() {
    echo -e "${BLUE}[PASSO]${NC} $1"
}

# ============================================
# VERIFICAÇÕES PRELIMINARES
# ============================================
check_adb() {
    log_step "Verificando conexão ADB..."
    if ! adb devices | grep -q "device"; then
        log_error "Nenhum dispositivo ADB conectado"
        log_info "Conecte o tablet via USB ou Wi-Fi: adb connect <IP>:5555"
        exit 1
    fi
    log_info "Dispositivo conectado: $(adb devices | grep device | head -1)"
}

check_root() {
    log_step "Verificando permissões root..."
    if ! adb shell su -c "id" 2>/dev/null | grep -q "uid=0"; then
        log_warn "Root não disponível - tentando habilitar..."
        adb root 2>/dev/null || true
        sleep 2
    fi
    log_info "Root habilitado"
}

create_tablet_dump() {
    log_step "Criando diretório de dump do tablet..."
    mkdir -p "$TABLET_DUMP"
    mkdir -p "$TABLET_DUMP/system/etc/wifi"
    mkdir -p "$TABLET_DUMP/data/misc/wifi"
    mkdir -p "$TABLET_DUMP/init"
    mkdir -p "$TABLET_DUMP/system/etc/permissions"
    log_info "Diretório: $TABLET_DUMP"
}

# ============================================
# EXTRAÇÃO DE ARQUIVOS CRÍTICOS
# ============================================
extract_wifi_configs() {
    log_step "Extraindo configurações Wi-Fi..."
    
    # /system/etc/wifi/
    if adb shell test -d /system/etc/wifi 2>/dev/null; then
        adb shell "ls /system/etc/wifi/" > /dev/null 2>&1 || true
        
        for f in wpa_supplicant.conf wpa_supplicant_overlay.conf p2p_supplicant_overlay.conf; do
            if adb shell test -f "/system/etc/wifi/$f" 2>/dev/null; then
                adb pull "/system/etc/wifi/$f" "$TABLET_DUMP/system/etc/wifi/" 2>/dev/null || true
                log_info "Extraído: /system/etc/wifi/$f"
            fi
        done
        
        # Listar todos os arquivos do diretório
        adb shell "ls -la /system/etc/wifi/" > "$TABLET_DUMP/system/etc/wifi/wifi_dir_listing.txt" 2>/dev/null || true
    fi
    
    # /data/misc/wifi/
    if adb shell test -d /data/misc/wifi 2>/dev/null; then
        for f in wpa_supplicant.conf p2p_supplicant.conf wpa_supplicant.conf.tmp p2p_supplicant.conf.tmp; do
            if adb shell test -f "/data/misc/wifi/$f" 2>/dev/null; then
                adb pull "/data/misc/wifi/$f" "$TABLET_DUMP/data/misc/wifi/" 2>/dev/null || true
                log_info "Extraído: /data/misc/wifi/$f"
            fi
        done
    fi
}

extract_system_props() {
    log_step "Extraindo propriedades do sistema..."
    
    # build.prop
    if adb shell test -f /system/build.prop 2>/dev/null; then
        adb pull /system/build.prop "$TABLET_DUMP/system/" 2>/dev/null || true
        log_info "Extraído: /system/build.prop"
    fi
    
    # getprop dump
    adb shell getprop > "$TABLET_DUMP/getprop.txt" 2>/dev/null || true
    log_info "Extraído: getprop"
    
    # default.prop (na raiz)
    if adb shell test -f /default.prop 2>/dev/null; then
        adb pull /default.prop "$TABLET_DUMP/" 2>/dev/null || true
        log_info "Extraído: /default.prop"
    fi
}

extract_init_scripts() {
    log_step "Extraindo scripts de init..."
    
    # init.*.rc files
    for rc_file in init.rc init.goldfish.rc init.trustzone.rc; do
        if adb shell test -f "/$rc_file" 2>/dev/null; then
            adb pull "/$rc_file" "$TABLET_DUMP/init/" 2>/dev/null || true
            log_info "Extraído: /$rc_file"
        fi
    done
    
    # init.sc8830.rc específico
    if adb shell test -f "/system/etc/init/hw/init.sc8830.rc" 2>/dev/null; then
        mkdir -p "$TABLET_DUMP/init/hw"
        adb pull "/system/etc/init/hw/init.sc8830.rc" "$TABLET_DUMP/init/hw/" 2>/dev/null || true
        log_info "Extraído: /system/etc/init/hw/init.sc8830.rc"
    fi
    
    if adb shell test -f "/init.sc8830.rc" 2>/dev/null; then
        adb pull "/init.sc8830.rc" "$TABLET_DUMP/init/" 2>/dev/null || true
        log_info "Extraído: /init.sc8830.rc"
    fi
    
    # listar todos os init files
    adb shell "ls -la /system/etc/init/ 2>/dev/null || ls -la /init* 2>/dev/null" > "$TABLET_DUMP/init/init_files_listing.txt" 2>/dev/null || true
}

extract_permissions() {
    log_step "Extraindo permissões..."
    
    if adb shell test -d /system/etc/permissions 2>/dev/null; then
        # Copiar permissões relevantes
        adb shell "su -c 'cp -r /system/etc/permissions/* /data/local/tmp/permissions_tmp 2>/dev/null'" 2>/dev/null || true
        adb pull /data/local/tmp/permissions_tmp "$TABLET_DUMP/system/etc/permissions/" 2>/dev/null || true
        rm -rf /data/local/tmp/permissions_tmp 2>/dev/null || true
        log_info "Extraído: /system/etc/permissions/"
    fi
}

extract_sepolicy() {
    log_step "Extraindo SELinux policy..."
    
    # Tentar extrair sepolicy
    if adb shell test -f /sepolicy 2>/dev/null; then
        adb pull /sepolicy "$TABLET_DUMP/" 2>/dev/null || true
        log_info "Extraído: /sepolicy"
    else
        log_warn "/sepolicy não encontrado (pode estar em ramdisk)"
    fi
    
    # Estado de SELinux
    adb shell getenforce > "$TABLET_DUMP/selinux_enforce.txt" 2>/dev/null || echo "unknown" > "$TABLET_DUMP/selinux_enforce.txt"
    log_info "SELinux status: $(cat "$TABLET_DUMP"/selinux_enforce.txt)"
}

extract_wifi_state() {
    log_step "Extraindo estado Wi-Fi/P2P..."
    
    # Estado de interfaces
    adb shell ip addr show wlan0 > "$TABLET_DUMP/wifi_wlan0_state.txt" 2>/dev/null || true
    adb shell ip addr show p2p0 > "$TABLET_DUMP/wifi_p2p0_state.txt" 2>/dev/null || true
    adb shell ip link show p2p0 > "$TABLET_DUMP/p2p0_link_state.txt" 2>/dev/null || true
    adb shell "wpa_supplicant -t -v" > "$TABLET_DUMP/wpa_supplicant_version.txt" 2>/dev/null || true
    
    # Listar processos relacionados
    adb shell ps | grep -E "wpa|wifi|p2p" > "$TABLET_DUMP/wifi_processes.txt" 2>/dev/null || true
    
    # Logs do kernel recentes (últimos 100 linhas)
    adb shell dmesg | tail -100 > "$TABLET_DUMP/dmesg_wifi_p2p.log" 2>/dev/null || true
}

# ============================================
# RESUMO E COMPRESSÃO
# ============================================
create_summary() {
    log_step "Criando resumo do dump..."
    
    cat > "$TABLET_DUMP/EXTRACTION_SUMMARY.txt" << EOF
========================================
RESUMO DA EXTRAÇÃO - SM-T113NU
Data: $(date)
========================================

Arquivos extraídos:
$(find "$TABLET_DUMP" -type f -name "*.conf" -o -name "*.txt" -o -name "*.sh" 2>/dev/null | sort | sed 's/^/  - /')

Tamanho total: $(du -sh "$TABLET_DUMP" 2>/dev/null | cut -f1)

Comandos úteis para comparação:
  diff -r logs/tablet_dump/ logs/upstream_tree/
  meld logs/tablet_dump/ logs/upstream_tree/

EOF
    
    log_info "Resumo criado: $TABLET_DUMP/EXTRACTION_SUMMARY.txt"
}

# ============================================
# FUNÇÃO PRINCIPAL
# ============================================
main() {
    echo "========================================"
    echo "  EXTRAÇÃO ESTADO ATUAL DO TABLET"
    echo "  Samsung Galaxy Tab E 7.0 (SM-T113NU)"
    echo "========================================"
    echo ""
    
    check_adb
    check_root
    create_tablet_dump
    
    echo ""
    log_info "Iniciando extração..."
    echo ""
    
    extract_wifi_configs
    extract_system_props
    extract_init_scripts
    extract_permissions
    extract_sepolicy
    extract_wifi_state
    
    create_summary
    
    echo ""
    echo "========================================"
    log_info "EXTRAÇÃO CONCLUÍDA!"
    echo "========================================"
    echo ""
    log_info "Arquivos salvos em: $TABLET_DUMP"
    echo ""
    log_info "Próximos passos:"
    echo "  1. Clonar device tree da LineageOS 14.1"
    echo "  2. Executar: scripts/compare_with_upstream.sh"
    echo ""
}

# Executar
main "$@"