# Guia de Scripts

## Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU)

Guia completo de todos os scripts disponíveis neste repositório.

---

## Scripts de Diagnóstico

### `scripts/debug_wifi_p2p.sh`

Ponto de entrada principal para diagnóstico Wi-Fi P2P.

**Uso:**
```bash
# Execução padrão (15 segundos)
./scripts/debug_wifi_p2p.sh

# Duração personalizada (ex: 30 segundos)
./scripts/debug_wifi_p2p.sh 30
```

**Recursos:**
- Detecção automática de conexão ADB (USB ou Wi-Fi)
- Ativação automática de `adb root`
- Captura de logs filtrados do Android e kernel
- Extração automática de arquivos de configuração
- Análise automática de AVC denied (SELinux)

---

## Scripts de Recuperação

### `scripts/extract_current_state.sh`

Extrai o estado atual do tablet.

**Uso:**
```bash
# Conectar o tablet
adb connect <IP>:5555

# Executar o script
./scripts/extract_current_state.sh
```

---

### `scripts/clone_upstream.py`

Clona a device tree da LineageOS 14.1.

**Uso:**
```bash
python3 scripts/clone_upstream.py
```

---

### `scripts/analyze_diff.py`

Compara configurações do tablet com upstream.

**Uso:**
```bash
python3 scripts/analyze_diff.py
```

**Saída:**
- `logs/diff_report.md` - Relatório de análise completo

---

### `scripts/apply_fix.sh`

Aplica correções recuperadas.

**Uso:**
```bash
./scripts/apply_fix.sh --apply     # Aplicar correções (com backup)
./scripts/apply_fix.sh --verify    # Verificar correção aplicada
./scripts/apply_fix.sh --help      # Mostrar ajuda
```

---

## Scripts de Teste

### `scripts/test_connection.sh`

Testa conexão ADB e informações do dispositivo.

**Uso:**
```bash
./scripts/test_connection.sh
```

---

### `scripts/test_patches.sh`

Suite de testes completa para todos os patches.

**Uso:**
```bash
./scripts/test_patches.sh
```

---

## Módulos (Arquitetura Clean Code)

Em `scripts/wifi_p2p/`:

| Script | Propósito |
|--------|-----------|
| `config.sh` | Variáveis de configuração |
| `logger.sh` | Funções de logging |
| `adb_helper.sh` | Funções auxiliares de ADB |
| `wifi_capture.sh` | Funções de captura Wi-Fi |
| `p2p_diagnostic.sh` | Funções de diagnóstico P2P |
| `main.sh` | Orquestrador principal |

---

## Guia Rápido

### Para tablet já funcionando (extrair e comparar):

```bash
# 1. Conectar tablet
adb connect <IP>:5555

# 2. Extrair estado atual
./scripts/extract_current_state.sh

# 3. Clonar upstream
python3 scripts/clone_upstream.py

# 4. Analisar diferenças
python3 scripts/analyze_diff.py

# 5. Revisar relatório
cat logs/diff_report.md
```

### Para nova instalação (diagnosticar e corrigir):

```bash
# 1. Conectar tablet
adb connect <IP>:5555

# 2. Executar diagnóstico
./scripts/debug_wifi_p2p.sh

# 3. Instalar patches
./scripts/wifi_p2p/install_patches.sh --all

# 4. Testar
./scripts/wifi_p2p/install_patches.sh --test
```