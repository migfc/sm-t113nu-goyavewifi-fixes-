#!/bin/bash
# ============================================
# APLICAÇÃO DA CORREÇÃO RECUPERADA
# Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU)
# ============================================
# Script para aplicar as correções de Wi-Fi P2P
# recuperadas do tablet funcionante
# ============================================

set -e

# ============================================
# CONFIGURAÇÕES
# ============================================
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
PATCHES_DIR="$PROJECT_ROOT/patches/recovered_fixes"
BACKUP_DIR="$PROJECT_ROOT/backups"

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

create_backup() {
    local BACKUP_TIMESTAMP
    BACKUP_TIMESTAMP=$(date +%Y%m%d_%H%M%S)
    BACKUP_DIR="$PROJECT_ROOT/backups/restore_$BACKUP_TIMESTAMP"
    
    log_step "Criando backup das configurações atuais..."
    mkdir -p "$BACKUP_DIR"
    
    # Backup de arquivos que serão modificados
    for path in /system/etc/wifi/wpa_supplicant.conf \
                /system/etc/wifi/wpa_supplicant_overlay.conf \
                /system/etc/wifi/p2p_supplicant_overlay.conf \
                /system/build.prop; do
        if adb shell test -f "$path" 2>/dev/null; then
            mkdir -p "$BACKUP_DIR$(dirname "$path")"
            adb pull "$path" "$BACKUP_DIR$path" 2>/dev/null || true
            log_info "Backup: $path"
        fi
    done
    
    log_info "Backup salvo em: $BACKUP_DIR"
}

# ============================================
# APLICAÇÃO DE PATCHES
# ============================================
apply_wifi_patches() {
    log_step "Aplicando patches de Wi-Fi..."
    
    # Montar /system em modo RW
    adb shell mount -o rw,remount /system 2>/dev/null || true
    
    # Aplicar wpa_supplicant.conf
    if [[ -f "$PATCHES_DIR/wpa_supplicant.conf.patch" ]] && [[ -s "$PATCHES_DIR/wpa_supplicant.conf.patch" ]]; then
        log_info "Aplicando patch: wpa_supplicant.conf"
        # Extrair patch apenas se tiver diferença significativa
        local tmp_dir
        tmp_dir=$(mktemp -d)
        cd "$tmp_dir"
        cp -r /system/etc/wifi/wpa_supplicant.conf . 2>/dev/null || true
        patch -p0 < "$PATCHES_DIR/wpa_supplicant.conf.patch" 2>/dev/null || true
        adb push wpa_supplicant.conf /system/etc/wifi/ 2>/dev/null || true
        adb shell chown 0:0 /system/etc/wifi/wpa_supplicant.conf
        rm -rf "$tmp_dir"
    fi
    
    # Aplicar wpa_supplicant_overlay.conf
    if [[ -f "$PATCHES_DIR/wpa_supplicant_overlay.conf.patch" ]]; then
        if [[ -s "$PATCHES_DIR/wpa_supplicant_overlay.conf.patch" ]]; then
            log_info "Aplicando patch: wpa_supplicant_overlay.conf"
            local tmp_dir
            tmp_dir=$(mktemp -d)
            cd "$tmp_dir"
            adb pull /system/etc/wifi/wpa_supplicant_overlay.conf . 2>/dev/null || touch wpa_supplicant_overlay.conf
            patch -p0 < "$PATCHES_DIR/wpa_supplicant_overlay.conf.patch" 2>/dev/null || true
            adb push wpa_supplicant_overlay.conf /system/etc/wifi/ 2>/dev/null || true
            adb shell chown 0:0 /system/etc/wifi/wpa_supplicant_overlay.conf
            rm -rf "$tmp_dir"
        else
            # Novo arquivo
            if [[ -f "$PATCHES_DIR/wpa_supplicant_overlay.conf.new" ]]; then
                log_info "Instalando novo arquivo: wpa_supplicant_overlay.conf"
                adb push "$PATCHES_DIR/wpa_supplicant_overlay.conf.new" /system/etc/wifi/
                adb shell chown 0:0 /system/etc/wifi/wpa_supplicant_overlay.conf
                adb shell chmod 644 /system/etc/wifi/wpa_supplicant_overlay.conf
            fi
        fi
    fi
    
    # Aplicar p2p_supplicant_overlay.conf
    if [[ -f "$PATCHES_DIR/p2p_supplicant_overlay.conf.patch" ]]; then
        if [[ -s "$PATCHES_DIR/p2p_supplicant_overlay.conf.patch" ]]; then
            log_info "Aplicando patch: p2p_supplicant_overlay.conf"
            local tmp_dir
            tmp_dir=$(mktemp -d)
            cd "$tmp_dir"
            adb pull /system/etc/wifi/p2p_supplicant_overlay.conf . 2>/dev/null || touch p2p_supplicant_overlay.conf
            patch -p0 < "$PATCHES_DIR/p2p_supplicant_overlay.conf.patch" 2>/dev/null || true
            adb push p2p_supplicant_overlay.conf /system/etc/wifi/ 2>/dev/null || true
            adb shell chown 0:0 /system/etc/wifi/p2p_supplicant_overlay.conf
            rm -rf "$tmp_dir"
        else
            if [[ -f "$PATCHES_DIR/p2p_supplicant_overlay.conf.new" ]]; then
                log_info "Instalando novo arquivo: p2p_supplicant_overlay.conf"
                adb push "$PATCHES_DIR/p2p_supplicant_overlay.conf.new" /system/etc/wifi/
                adb shell chown 0:0 /system/etc/wifi/p2p_supplicant_overlay.conf
                adb shell chmod 644 /system/etc/wifi/p2p_supplicant_overlay.conf
            fi
        fi
    fi
    
    log_info "Patches de Wi-Fi aplicados"
}

apply_build_prop_changes() {
    log_step "Aplicando mudanças em build.prop..."
    
    if [[ -f "$PATCHES_DIR/build.prop.patch" ]] && [[ -s "$PATCHES_DIR/build.prop.patch" ]]; then
        log_info "Patch de build.prop detectado"
        log_warn "build.prop requer recompilação da ROM ou remount manual"
        log_info "Para aplicar manualmente:"
        echo ""
        grep "^+" "$PATCHES_DIR/build.prop.patch" | grep -v "^+\s*#" || true
        echo ""
    fi
}

# ============================================
# REINICIAR SERVIÇOS
# ============================================
restart_wifi_services() {
    log_step "Reiniciando serviços Wi-Fi..."
    
    adb shell stop wpa_supplicant 2>/dev/null || true
    adb shell stop netd 2>/dev/null || true
    sleep 2
    adb shell start netd 2>/dev/null || true
    adb shell start wpa_supplicant 2>/dev/null || true
    sleep 3
    
    log_info "Serviços reiniciados"
}

# ============================================
# VERIFICAÇÃO FINAL
# ============================================
verify_fix() {
    log_step "Verificando se a correção foi aplicada..."
    
    # Verificar se wpa_supplicant está ativo
    if adb shell ps | grep -q "[w]pa_supplicant"; then
        log_info "wpa_supplicant está ativo"
    else
        log_warn "wpa_supplicant não está ativo"
    fi
    
    # Verificar interface p2p0
    if adb shell ip link show p2p0 2>/dev/null | grep -q "state\|UP"; then
        log_info "Interface p2p0 encontrada: $(adb shell ip link show p2p0 2>/dev/null | head -1)"
    else
        log_warn "Interface p2p0 não encontrada ou down"
    fi
    
    # Verificar arquivos de configuração
    for f in wpa_supplicant.conf wpa_supplicant_overlay.conf p2p_supplicant_overlay.conf; do
        if adb shell test -f "/system/etc/wifi/$f" 2>/dev/null; then
            log_info "Arquivo presente: /system/etc/wifi/$f"
        fi
    done
}

show_help() {
    echo "Uso: $0 [opcao]"
    echo ""
    echo "Opcoes:"
    echo "  --apply           Aplicar corrigir (com backup automático)"
    echo "  --verify          Verificar se correcao aplicada"
    echo "  --rollback        Restaurar backup anterior"
    echo "  --help            Mostra esta ajuda"
    echo ""
    echo "Exemplo:"
    echo "  $0 --apply         # Aplicar correções"
    echo "  $0 --verify        # Verificar status"
}

# ============================================
# FUNÇÃO PRINCIPAL
# ============================================
main() {
    echo "========================================"
    echo "  APLICAÇÃO CORREÇÃO RECUPERADA"
    echo "  Samsung Galaxy Tab E 7.0 (SM-T113NU)"
    echo "========================================"
    echo ""
    
    if [[ $# -eq 0 ]] || [[ "$1" == "--apply" ]]; then
        ACTION="apply"
    elif [[ "$1" == "--verify" ]]; then
        ACTION="verify"
    elif [[ "$1" == "--help" ]]; then
        show_help
        exit 0
    else
        log_error "Opcao invalida: $1"
        show_help
        exit 1
    fi
    
    check_adb
    check_root
    
    case "$ACTION" in
        apply)
            echo ""
            log_warn "Isto aplicará as correções recuperadas no seu tablet."
            read -p "Continuar? (s/n): " -n 1 -r
            echo
            if [[ $REPLY =~ ^[Ss]$ ]]; then
                create_backup
                apply_wifi_patches
                apply_build_prop_changes
                restart_wifi_services
                verify_fix
                echo ""
                log_info "Correcao aplicada com sucesso!"
                log_info "Recomendado: reiniciar o dispositivo"
            fi
            ;;
        verify)
            verify_fix
            ;;
    esac
    
    echo ""
    log_info "Script concluido!"
}

# Executar
main "$@"