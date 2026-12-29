# Guia de Testes

## Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU)

Suite de testes automatizada para validar scripts, patches e funcionalidade do hardware.

---

## Executando Testes

### Executar Todos os Testes
```bash
python3 tests/run_all_tests.py
```

### Executar por Categoria
```bash
# Testes Unitários e Estáticos (não precisa dispositivo)
python3 tests/run_all_tests.py --unit

# Testes de Integração (requer conexão com dispositivo)
python3 tests/run_all_tests.py --integration

# Testes Funcionais de Hardware
python3 tests/run_all_tests.py --hardware

# Testes de Estresse e Regressão
python3 tests/run_all_tests.py --stress

# Testes Rápidos (exclui estresse)
python3 tests/run_all_tests.py --quick
```

---

## Categorias de Testes

### 1. Testes Estáticos e Unitários

Executam offline, sem necessidade de dispositivo.

**Testes:**
- Sintaxe de scripts Bash (`bash -n`)
- Shellcheck (se instalado)
- Verificação de sintaxe Python
- Detecção de quebras de linha CRLF
- Verificação de chaves duplicadas
- Cobertura do .gitignore
- Compatibilidade wpa_supplicant
- Validação da ferramenta de backup
- Teste de geração de manifest

### 2. Testes de Integração

Testam conexão ADB e ciclo de recuperação.

**Testes:**
- Conexão ADB
- Acesso root
- Estado de montagem de partições
- Ciclo backup/restauração
- Status do serviço Wi-Fi

### 3. Testes Funcionais de Hardware

Testam funcionalidade real via ADB.

**Testes:**
- Interface wlan0
- Interfaces P2P (p2p0, p2p-dev-wlan0)
- Erros wpa_supplicant
- AVC SELinux
- Certificados SSL
- ZRAM
- Gerenciamento de energia
- Sensores
- Áudio
- Armazenamento

### 4. Testes de Estresse e Regressão

Testam estabilidade sob estresse.

**Testes:**
- Ciclos de ligar/desligar Wi-Fi
- Pressão de memória
- Detecção de erros kernel
- Regressão SELinux AVC
- Estabilidade P2P

---

## Instalando Git Hooks

```bash
./scripts/install_git_hooks.sh
```

---

## Relatório de Testes

Após executar:
- `logs/test_report.md` - Relatório em Markdown
- `logs/test_results.json` - Resultados em JSON

---

## Início Rápido

```bash
# 1. Instalar hooks (opcional)
./scripts/install_git_hooks.sh

# 2. Testes estáticos
python3 tests/run_all_tests.py --unit

# 3. Testes de hardware
python3 tests/run_all_tests.py --hardware

# 4. Revisar relatório
cat logs/test_report.md
```