#!/bin/bash
# ============================================
# COMPARAÇÃO COM ÁRVORE UPSTREAM
# Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU)
# ============================================
# Script para comparar configurações do tablet
# com a device tree da LineageOS 14.1
# ============================================

set -e

# ============================================
# CONFIGURAÇÕES
# ============================================
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
TABLET_DUMP="$PROJECT_ROOT/logs/tablet_dump"
UPSTREAM_DIR="$PROJECT_ROOT/logs/upstream_tree"
PATCHES_DIR="$PROJECT_ROOT/patches/recovered_fixes"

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
# CLONAR ÁRVORE UPSTREAM
# ============================================
clone_upstream() {
    log_step "Clonando device tree LineageOS 14.1..."
    
    mkdir -p "$UPSTREAM_DIR"
    
    # Clonar device tree
    if [[ ! -d "$UPSTREAM_DIR/android_device_samsung_goyavewifi/.git" ]]; then
        log_info "Clonando android_device_samsung_goyavewifi..."
        git clone --depth 1 -b cm-14.1 \
            https://github.com/LineageOS/android_device_samsung_goyavewifi.git \
            "$UPSTREAM_DIR/android_device_samsung_goyavewifi" 2>/dev/null || \
        log_warn "Falha ao clonar device tree (possivelmente não existe)"
    fi
    
    # Clonar vendor tree
    if [[ ! -d "$UPSTREAM_DIR/android_vendor_samsung_goyavewifi/.git" ]]; then
        log_info "Clonando android_vendor_samsung_goyavewifi..."
        git clone --depth 1 -b cm-14.1 \
            https://github.com/LineageOS/android_vendor_samsung_goyavewifi.git \
            "$UPSTREAM_DIR/android_vendor_samsung_goyavewifi" 2>/dev/null || \
        log_warn "Falha ao clonar vendor tree (possivelmente não existe)"
    fi
    
    # Clonar kernel (se disponível)
    if [[ ! -d "$UPSTREAM_DIR/kernel_sprd/.git" ]]; then
        log_info "Clonando kernel Spreadtrum..."
        git clone --depth 1 -b cm-14.1 \
            https://github.com/LineageOS/kernel_sprd.git \
            "$UPSTREAM_DIR/kernel_sprd" 2>/dev/null || \
        log_warn "Falha ao clonar kernel (possivelmente não existe)"
    fi
    
    log_info "Clone concluído"
}

# ============================================
# LOCALIZAR ARQUIVOS CRÍTICOS NA UPSTREAM
# ============================================
find_upstream_wifi_files() {
    log_step "Localizando arquivos Wi-Fi na upstream tree..."
    
    mkdir -p "$UPSTREAM_DIR/wifi_configs"
    
    # Procurar por arquivos de configuração
    find "$UPSTREAM_DIR" -name "*wpa_supplicant*.conf" -type f 2>/dev/null | while read -r f; do
        cp "$f" "$UPSTREAM_DIR/wifi_configs/" 2>/dev/null || true
        log_info "Copiado: $(basename "$f")"
    done
    
    find "$UPSTREAM_DIR" -name "*p2p*.conf" -type f 2>/dev/null | while read -r f; do
        cp "$f" "$UPSTREAM_DIR/wifi_configs/" 2>/dev/null || true
        log_info "Copiado: $(basename "$f")"
    done
    
    find "$UPSTREAM_DIR" -name "*.rc" -type f 2>/dev/null | while read -r f; do
        mkdir -p "$UPSTREAM_DIR/init"
        cp "$f" "$UPSTREAM_DIR/init/" 2>/dev/null || true
    done
    
    find "$UPSTREAM_DIR" -name "build.prop" -type f 2>/dev/null | while read -r f; do
        mkdir -p "$UPSTREAM_DIR/system"
        cp "$f" "$UPSTREAM_DIR/system/" 2>/dev/null || true
    done
    
    log_info "Busca concluída"
}

# ============================================
# GERAR DIFFS
# ============================================
generate_diffs() {
    log_step "Gerando diffs..."
    
    mkdir -p "$PATCHES_DIR"
    
    # Comparar wpa_supplicant.conf
    if [[ -f "$TABLET_DUMP/system/etc/wifi/wpa_supplicant.conf" ]]; then
        if [[ -f "$UPSTREAM_DIR/wifi_configs/wpa_supplicant.conf" ]]; then
            diff -u "$UPSTREAM_DIR/wifi_configs/wpa_supplicant.conf" \
                  "$TABLET_DUMP/system/etc/wifi/wpa_supplicant.conf" \
                  > "$PATCHES_DIR/wpa_supplicant.conf.patch" 2>/dev/null || true
            log_info "Gerado: wpa_supplicant.conf.patch"
        fi
    fi
    
    # Comparar wpa_supplicant_overlay.conf
    if [[ -f "$TABLET_DUMP/system/etc/wifi/wpa_supplicant_overlay.conf" ]]; then
        if [[ -f "$UPSTREAM_DIR/wifi_configs/wpa_supplicant_overlay.conf" ]]; then
            diff -u "$UPSTREAM_DIR/wifi_configs/wpa_supplicant_overlay.conf" \
                  "$TABLET_DUMP/system/etc/wifi/wpa_supplicant_overlay.conf" \
                  > "$PATCHES_DIR/wpa_supplicant_overlay.conf.patch" 2>/dev/null || true
            log_info "Gerado: wpa_supplicant_overlay.conf.patch"
        else
            # Copiar como novo arquivo se não existia no upstream
            cp "$TABLET_DUMP/system/etc/wifi/wpa_supplicant_overlay.conf" \
               "$PATCHES_DIR/wpa_supplicant_overlay.conf.new"
            log_info "Novo arquivo: wpa_supplicant_overlay.conf (não existia no upstream)"
        fi
    fi
    
    # Comparar p2p_supplicant_overlay.conf
    if [[ -f "$TABLET_DUMP/system/etc/wifi/p2p_supplicant_overlay.conf" ]]; then
        if [[ -f "$UPSTREAM_DIR/wifi_configs/p2p_supplicant_overlay.conf" ]]; then
            diff -u "$UPSTREAM_DIR/wifi_configs/p2p_supplicant_overlay.conf" \
                  "$TABLET_DUMP/system/etc/wifi/p2p_supplicant_overlay.conf" \
                  > "$PATCHES_DIR/p2p_supplicant_overlay.conf.patch" 2>/dev/null || true
            log_info "Gerado: p2p_supplicant_overlay.conf.patch"
        else
            cp "$TABLET_DUMP/system/etc/wifi/p2p_supplicant_overlay.conf" \
               "$PATCHES_DIR/p2p_supplicant_overlay.conf.new"
            log_info "Novo arquivo: p2p_supplicant_overlay.conf (não existia no upstream)"
        fi
    fi
    
    # Comparar init scripts
    for rc_file in init.rc init.goldfish.rc init.trustzone.rc; do
        if [[ -f "$TABLET_DUMP/init/$rc_file" ]]; then
            if [[ -f "$UPSTREAM_DIR/init/$rc_file" ]]; then
                diff -u "$UPSTREAM_DIR/init/$rc_file" \
                      "$TABLET_DUMP/init/$rc_file" \
                      > "$PATCHES_DIR/${rc_file%.rc}.patch" 2>/dev/null || true
                log_info "Gerado: ${rc_file%.rc}.patch"
            fi
        fi
    done
    
    # Comparar build.prop
    if [[ -f "$TABLET_DUMP/system/build.prop" ]] && [[ -f "$UPSTREAM_DIR/system/build.prop" ]]; then
        diff -u "$UPSTREAM_DIR/system/build.prop" \
              "$TABLET_DUMP/system/build.prop" \
              > "$PATCHES_DIR/build.prop.patch" 2>/dev/null || true
        log_info "Gerado: build.prop.patch"
    fi
}

# ============================================
# ANALISAR DIFFS SIGNIFICATIVOS
# ============================================
analyze_diffs() {
    log_step "Analisando diffs..."
    
    echo ""
    echo "=== DIFF SIGNIFICATIVOS ==="
    echo ""
    
    for patch in "$PATCHES_DIR"/*.patch; do
        if [[ -f "$patch" ]] && [[ -s "$patch" ]]; then
            echo "--- $(basename "$patch") ---"
            # Mostrar apenas linhas com adições (+) que não são comentários
            grep "^+\|^-" "$patch" | grep -v "^+\s*#" | grep -v "^-\s*#" | head -20
            echo ""
        fi
    done
}

# ============================================
# GERAR RELATÓRIO FINAL
# ============================================
generate_report() {
    log_step "Gerando relatório final..."
    
    cat > "$PATCHES_DIR/RECOVERED_FIX_SUMMARY.md" << 'REPORT_HEADER'
# Relatório de Correção Recuperada

## Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU)
## Spreadtrum SC8830 / Android 7.1 Nougat

---

## Resumo

Este relatório documenta as correções recuperadas do tablet onde o problema de Wi-Fi Direct (P2P) estava funcionando.

---

## Arquivos Modificados

REPORT_HEADER

    # Adicionar seção de arquivos
    echo "### Arquivos de Configuração Wi-Fi" >> "$PATCHES_DIR/RECOVERED_FIX_SUMMARY.md"
    echo "" >> "$PATCHES_DIR/RECOVERED_FIX_SUMMARY.md"
    
    for conf_file in wpa_supplicant.conf wpa_supplicant_overlay.conf p2p_supplicant_overlay.conf; do
        if [[ -f "$PATCHES_DIR/$conf_file.patch" ]]; then
            echo "- **$conf_file**" >> "$PATCHES_DIR/RECOVERED_FIX_SUMMARY.md"
        fi
    done
    
    cat >> "$PATCHES_DIR/RECOVERED_FIX_SUMMARY.md" << 'REPORT_FOOTER'

### Arquivos de Inicialização

- **build.prop** - Propriedades do sistema
- **init scripts** - Scripts de inicialização

---

## Próximos Passos

1. Revisar cada patch em `patches/recovered_fixes/`
2. Testar as correções em uma instalação limpa
3. Documentar os motivos das mudanças

---

## Comandos Úteis

```bash
# Ver aplicar um patch específico
patch -p1 < patches/recovered_fixes/wpa_supplicant.conf.patch

# Ver diferenças detalhadas
diff -u logs/upstream_tree/... logs/tablet_dump/...
```
REPORT_FOOTER

    log_info "Relatório gerado: $PATCHES_DIR/RECOVERED_FIX_SUMMARY.md"
}

# ============================================
# FUNÇÃO PRINCIPAL
# ============================================
main() {
    echo "========================================"
    echo "  COMPARAÇÃO COM UPSTREAM"
    echo "  Samsung Galaxy Tab E 7.0 (SM-T113NU)"
    echo "========================================"
    echo ""
    
    if [[ ! -d "$TABLET_DUMP" ]]; then
        log_error "Diretório do dump do tablet não encontrado"
        log_info "Execute primeiro: ./scripts/extract_current_state.sh"
        exit 1
    fi
    
    log_info "Diretório do tablet: $TABLET_DUMP"
    log_info "Diretório upstream: $UPSTREAM_DIR"
    log_info "Patches de saída: $PATCHES_DIR"
    
    clone_upstream
    find_upstream_wifi_files
    generate_diffs
    analyze_diffs
    generate_report
    
    echo ""
    echo "========================================"
    log_info "COMPARAÇÃO CONCLUÍDA!"
    echo "========================================"
    echo ""
    log_info "Patches salvos em: $PATCHES_DIR"
    echo ""
    log_info "Revise os arquivos .patch gerados"
    log_info "Atualize docs/en/RECOVERED_FIX.md com os detalhes"
    echo ""
}

# Executar
main "$@"