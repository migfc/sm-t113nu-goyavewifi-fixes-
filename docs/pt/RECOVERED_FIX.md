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
python3 scripts/clone_upstream.py
python3 scripts/analyze_diff.py
```

---

## Passo 3: Revisar os Patches Gerados

Verifique os patches gerados:

```bash
# Verificar relatório gerado
cat logs/diff_report.md
```

---

## Passo 4: Aplicar as Correções

Para testar as correções em uma instalação limpa:

```bash
./scripts/apply_fix.sh --apply
```

---

## Opções dos Scripts

### extract_current_state.sh

```bash
./scripts/extract_current_state.sh
```

### apply_fix.sh

```bash
./scripts/apply_fix.sh --apply     # Aplicar correções (com backup)
./scripts/apply_fix.sh --verify    # Verificar se correcao aplicada
./scripts/apply_fix.sh --help      # Mostrar ajuda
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
3. Verifique SELinux: `adb shell getenforce`

---

## Documentação Relacionada

- `docs/en/WIFI_P2P.md` - Documentação técnica completa
- `patches/wifi_p2p/README.md` - Guia de patches