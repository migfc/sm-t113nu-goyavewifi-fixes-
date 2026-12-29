#!/bin/bash
# ============================================
# INSTALAÇÃO E BACKUP DE PATCHES P2P
# ============================================
# Script para instalar correções Wi-Fi Direct no SM-T113NU
# Faz backup automático das configurações atuais
# ============================================

set -e

# ============================================
# CONFIGURAÇÕES
# ============================================
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
BACKUP_DIR="$PROJECT_ROOT/backups"
PATCHES_DIR="$PROJECT_ROOT/patches/wifi_p2p"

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

check_device() {
    log_step "Verificando dispositivo alvo..."
    MODEL=$(adb shell getprop ro.product.model 2>/dev/null || echo "unknown")
    BUILD=$(adb shell getprop ro.build.version.release 2>/dev/null || echo "unknown")
    log_info "Modelo: $MODEL"
    log_info "Android: $BUILD"
}

create_backup_dir() {
    log_step "Criando diretório de backup..."
    mkdir -p "$BACKUP_DIR/$(date +%Y%m%d_%H%M%S)"
    log_info "Backup salvo em: $BACKUP_DIR/$(date +%Y%m%d_%H%M%S)"
}

# ============================================
# FUNÇÕES DE BACKUP
# ============================================
backup_wifi_config() {
    local BACKUP_TIMESTAMP
    BACKUP_TIMESTAMP=$(date +%Y%m%d_%H%M%S)
    local DEST="$BACKUP_DIR/$BACKUP_TIMESTAMP"
    
    log_step "Fazendo backup das configurações Wi-Fi..."
    
    # Criar diretório de backup
    mkdir -p "$DEST/wifi_configs"
    
    # Backup de arquivos de configuração
    if adb shell test -f /system/etc/wifi/wpa_supplicant_overlay.conf 2>/dev/null; then
        adb pull /system/etc/wifi/wpa_supplicant_overlay.conf "$DEST/wifi_configs/wpa_supplicant_overlay.conf" 2>/dev/null || true
        log_info "Backup: wpa_supplicant_overlay.conf"
    fi
    
    if adb shell test -f /system/etc/wifi/p2p_supplicant_overlay.conf 2>/dev/null; then
        adb pull /system/etc/wifi/p2p_supplicant_overlay.conf "$DEST/wifi_configs/p2p_supplicant_overlay.conf" 2>/dev/null || true
        log_info "Backup: p2p_supplicant_overlay.conf"
    fi
    
    if adb shell test -d /system/etc/wifi 2>/dev/null; then
        adb shell ls -la /system/etc/wifi/ > "$DEST/wifi_configs/wifi_dir_listing.txt" 2>/dev/null || true
    fi
    
    log_info "Backup concluído em: $DEST"
}

# ============================================
# FUNÇÕES DE INSTALAÇÃO
# ============================================
install_wifi_configs() {
    log_step "Instalando configurações Wi-Fi..."
    
    # Verificar se /system está montado em RW
    adb shell mount -o rw,remount /system 2>/dev/null || true
    
    # Instalar wpa_supplicant_overlay.conf
    if [[ -f "$PATCHES_DIR/wifi_configs/wpa_supplicant_overlay.conf" ]]; then
        adb push "$PATCHES_DIR/wifi_configs/wpa_supplicant_overlay.conf" /system/etc/wifi/
        adb shell chown 0:0 /system/etc/wifi/wpa_supplicant_overlay.conf
        adb shell chmod 644 /system/etc/wifi/wpa_supplicant_overlay.conf
        log_info "Instalado: wpa_supplicant_overlay.conf"
    fi
    
    # Instalar p2p_supplicant_overlay.conf
    if [[ -f "$PATCHES_DIR/wifi_configs/p2p_supplicant_overlay.conf" ]]; then
        adb push "$PATCHES_DIR/wifi_configs/p2p_supplicant_overlay.conf" /system/etc/wifi/
        adb shell chown 0:0 /system/etc/wifi/p2p_supplicant_overlay.conf
        adb shell chmod 644 /system/etc/wifi/p2p_supplicant_overlay.conf
        log_info "Instalado: p2p_supplicant_overlay.conf"
    fi
}

install_selinux_policy() {
    log_step "SELinux Policy (manual)"
    log_warn "A política SELinux precisa ser compilada e instalada manualmente"
    log_info "Para instalação, siga: patches/wifi_p2p/README.md - Seção SELinux"
    log_info "Ou teste com: adb shell setenforce 0"
}

install_init_patch() {
    log_step "Patch de init (manual)"
    log_warn "O patch de init.sc8830.rc requer recompilação da ROM"
    log_info "Para aplicação, consulte: patches/wifi_p2p/README.md"
}

# ============================================
# TESTE DE FUNCIÃO
# ============================================
test_p2p_interface() {
    log_step "Testando interface P2P..."
    
    # Reiniciar serviços
    log_info "Reiniciando serviços Wi-Fi..."
    adb shell stop wpa_supplicant 2>/dev/null || true
    adb shell stop netd 2>/dev/null || sleep 2
    sleep 2
    adb shell start netd 2>/dev/null || true
    adb shell start wpa_supplicant 2>/dev/null || true
    sleep 3
    
    # Verificar interface p2p0
    if adb shell ip link show p2p0 2>/dev/null | grep -q "UP\|state"; then
        log_info "Interface p2p0 encontrada"
        adb shell ip addr show p2p0
    else
        log_warn "Interface p2p0 não encontrada ou down"
        log_info "Verifique dmesg: adb shell dmesg | grep p2p"
    fi
}

# ============================================
# MENU PRINCIPAL
# ============================================
show_help() {
    echo "Uso: $0 [opcao]"
    echo ""
    echo "Opcoes:"
    echo "  --backup          Faz apenas backup das configuracoes atuais"
    echo "  --install         Instala apenas os patches (nao faz backup)"
    echo "  --test            Testa a interface P2P apos instalacao"
    echo "  --all             Backup + instalacao (padrao)"
    echo "  --help            Mostra esta ajuda"
    echo ""
    echo "Exemplo:"
    echo "  $0 --all           # Backup e instala"
    echo "  $0 --backup        # Apenas backup"
    echo "  $0 --install       # Apenas instalar"
}

# ============================================
# FUNCAO PRINCIPAL
# ============================================
main() {
    echo "===================================="
    echo "  PATCH INSTALLER - Wi-Fi P2P SM-T113NU"
    echo "===================================="
    echo ""
    
    # Verificar argumentos
    if [[ $# -eq 0 ]] || [[ "$1" == "--all" ]]; then
        ACTION="all"
    elif [[ "$1" == "--backup" ]]; then
        ACTION="backup"
    elif [[ "$1" == "--install" ]]; then
        ACTION="install"
    elif [[ "$1" == "--test" ]]; then
        ACTION="test"
    elif [[ "$1" == "--help" ]]; then
        show_help
        exit 0
    else
        log_error "Opcao invalida: $1"
        show_help
        exit 1
    fi
    
    # Executar acoes
    check_adb
    check_device
    
    case "$ACTION" in
        backup)
            create_backup_dir
            backup_wifi_config
            ;;
        install)
            install_wifi_configs
            install_selinux_policy
            install_init_patch
            ;;
        test)
            test_p2p_interface
            ;;
        all)
            create_backup_dir
            backup_wifi_config
            echo ""
            log_warn "Vai instalar os patches? O dispositivo precisa estar com root"
            read -p "Continuar? (s/n): " -n 1 -r
            echo
            if [[ $REPLY =~ ^[Ss]$ ]]; then
                install_wifi_configs
                install_selinux_policy
                install_init_patch
                echo ""
                log_info "Instalacao concluida!"
                log_info "Recomendado: reiniciar o dispositivo"
                read -p "Deseja testar a interface P2P? (s/n): " -n 1 -r
                echo
                if [[ $REPLY =~ ^[Ss]$ ]]; then
                    test_p2p_interface
                fi
            fi
            ;;
    esac
    
    echo ""
    log_info "Script concluido!"
}

# Executar
main "$@"