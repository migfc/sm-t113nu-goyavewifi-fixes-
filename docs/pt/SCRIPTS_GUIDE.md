# Guia de Scripts

## Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU)

Guia rápido de todos os scripts disponíveis.

---

## Scripts de Diagnóstico

### `scripts/debug_wifi_p2p.sh`

Script principal de diagnóstico Wi-Fi P2P.

```bash
./scripts/debug_wifi_p2p.sh        # Execução padrão
```

---

## Scripts de Recuperação

### `scripts/extract_current_state.sh`

Extrai o estado atual do tablet.

```bash
./scripts/extract_current_state.sh
```

---

### `scripts/clone_upstream.py`

Clona device tree upstream.

```bash
python3 scripts/clone_upstream.py
```

---

### `scripts/analyze_diff.py`

Analisa diferenças e gera relatório.

```bash
python3 scripts/analyze_diff.py
```

---

### `scripts/apply_fix.sh`

Aplica correções recuperadas.

```bash
./scripts/apply_fix.sh --apply
./scripts/apply_fix.sh --verify
```

---

## Scripts de Teste

### `scripts/test_connection.sh`

Testa conexão ADB.

```bash
./scripts/test_connection.sh
```

---

### `scripts/test_patches.sh`

Suite de testes completa.

```bash
./scripts/test_patches.sh
```

---

## Fluxo Rápido

```bash
# 1. Extrair estado
./scripts/extract_current_state.sh

# 2. Clonar upstream
python3 scripts/clone_upstream.py

# 3. Analisar
python3 scripts/analyze_diff.py

# 4. Aplicar correções
./scripts/apply_fix.sh --apply
```