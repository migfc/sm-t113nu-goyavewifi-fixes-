# Guia de Recuperação de Correções

## Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU)

Este documento descreve como recuperar as correções que você aplicou ao seu tablet e que foram perdidas devido à exclução acidental do repositório.

---

## Passo 1: Extrair o Estado Atual do Tablet

O tablet atualmente funciona com as correções aplicadas. Vamos extrair essas configurações:

```bash
# Conectar o tablet via USB ou Wi-Fi
adb connect <IP>:5555

# Executar o script de extração
./scripts/extract_current_state.sh
```

**O que este script faz:**
- Faz backup de `adb root`
- Extrai arquivos de configuração Wi-Fi de `/system/etc/wifi/`
- Extrai `build.prop` e `default.prop`
- Extrai scripts de `init`
- Extrai `getprop` do dispositivo
- Salva tudo em `logs/tablet_dump/`

---

## Passo 2: Comparar com a Device Tree Upstream

Agora vamos comparar com a versão original da LineageOS 14.1:

```bash
./scripts/compare_with_upstream.sh
```

**O que este script faz:**
- Clona a device tree `cm-14.1` (LineageOS 14.1)
- Localiza arquivos Wi-Fi relevantes
- Gera diffs entre tablet e upstream
- Salva patches em `patches/recovered_fixes/`

---

## Passo 3: Revisar os Patches Gerados

Verifique os patches gerados:

```bash
ls -la patches/recovered_fixes/
```

Os arquivos relevantes são:
- `wpa_supplicant.conf.patch` - Mudanças no wpa_supplicant
- `wpa_supplicant_overlay.conf.patch` - Overlay de configuração
- `p2p_supplicant_overlay.conf.patch` - Configurações P2P
- `build.prop.patch` - Propriedades do sistema
- `RECOVERED_FIX_SUMMARY.md` - Resumo dos changes

---

## Passo 4: Aplicar as Correções

Para testar as correções em uma instalação limpa:

```bash
./scripts/apply_fix.sh --apply
```

**O que este script faz:**
- Faz backup automático das configurações atuais
- Aplica patches um por um
- Reinicia serviços Wi-Fi
- Verifica se a interface P2P está funcionando

---

## Opções dos Scripts

### extract_current_state.sh

```bash
./scripts/extract_current_state.sh
```

### compare_with_upstream.sh

```bash
./scripts/compare_with_upstream.sh
```

### apply_fix.sh

```bash
./scripts/apply_fix.sh --apply     # Aplicar correções (com backup)
./scripts/apply_fix.sh --verify    # Verificar se correção aplicada
./scripts/apply_fix.sh --help      # Mostrar ajuda
```

---

## Estrutura Gerada

```
logs/
├── tablet_dump/              # Estado extraído do tablet
│   ├── system/
│   │   ├── etc/wifi/
│   │   └── build.prop
│   ├── data/misc/wifi/
│   ├── getprop.txt
│   └── dmesg_wifi_p2p.log
├── upstream_tree/            # Device tree upstream
│   ├── android_device_samsung_goyavewifi/
│   └── android_vendor_samsung_goyavewifi/
└── wifi_p2p_debug.log       # Se existir

patches/
└── recovered_fixes/
    ├── *.patch              # Patches gerados
    └── RECOVERED_FIX_SUMMARY.md
```

---

## Dica: Salvar a Correção

Depois de confirmar que os patches funcionam, salve-os:

```bash
# Copiar para a pasta de patches permanentes
cp patches/recovered_fixes/*.patch patches/wifi_p2p/wifi_configs/

# Atualizar o README com o status
git add patches/wifi_p2p/
git commit -m "Add recovered patches for Wi-Fi P2P fix"
```

---

## Solução de Problemas

### Tablet não conecta via ADB

1. Verifique o cable USB
2. Ative "Depuração USB" nas opções de desenvolvedor
3. Tente `adb kill-server && adb start-server`

### Root não funciona

1. Verifique se a ROM permite root
2. Tente `adb root` antes de cada comando
3. Em modo recovery, use `adb remount`

### Interface p2p0 não sobe

1. Verifique os logs: `adb logcat -d | grep -i p2p`
2. Reinicie wpa_supplicant: `./scripts/apply_fix.sh --apply`
3. Verifique SELinux: `adb shell getenforce` (deveria ser permissivo ou enforcing com as regras corretas)

---

## Contato

Para problemas técnicos, consulte:
- `docs/en/WIFI_P2P.md` - Documentação técnica completa
- `patches/wifi_p2p/README.md` - Guia de patches
- Issue tracker do repositório