# Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU / goyavewifi) - Correções & Engenharia Reversa

Projeto focado em diagnóstico, engenharia reversa de blobs proprietários (Spreadtrum SC8830 / Android 4.4.4 `KTU84P.T113NUUBU0AQB1`) e desenvolvimento de patches assistido por IA para ROMs customizadas (LineageOS 14.1 / 15.1).

## Status do Hardware Atual

- [x] Boot / TWRP 3.0.2-0 / LineageOS 14.1
- [x] Wi-Fi / Bluetooth / Áudio / GPS
- [x] Wi-Fi Direct (P2P) - *Configurações e patches preparados*
- [ ] Certificados SSL Modernos (`ISRG Root X1`) e ajuste de ZRAM
- [ ] Câmeras (`libcamoem.so` / `camera.sc8830.so`) - *Requer shims KitKat -> Nougat/Oreo*
- [ ] Aceleração de vídeo / Gravação de tela (OMX / Mali-400)

## Status do Wi-Fi Direct (P2P)

### Script de Diagnóstico

O script `scripts/debug_wifi_p2p.sh` coleta informações essenciais para identificar problemas de Wi-Fi Direct:

```bash
# Execução padrão (captura de 15 segundos)
./scripts/debug_wifi_p2p.sh

# Duração personalizada (ex.: 30 segundos)
./scripts/debug_wifi_p2p.sh 30
```

**Recursos:**
- ✅ Detecção automática de conexão ADB (USB ou Wi-Fi)
- ✅ Ativação automática de `adb root`
- ✅ Captura de logs filtrados do Android e kernel
- ✅ Extração automática de arquivos de configuração
- ✅ Análise automática de AVC denied (SELinux)
- ✅ Execução completa sem interação manual

**Durante a execução:**
- O script pausa para você abrir Configurações > Wi-Fi > Avançado > Wi-Fi Direct no tablet
- Após pressionar ENTER, ele captura automaticamente os logs

### Saída Gerada

Após executar o script:
- `logs/wifi_p2p_debug.log` - Logs filtrados do Android
- `logs/dmesg_wifi_p2p.log` - Logs do kernel
- `logs/wifi_configs/` - Arquivos de configuração Wi-Fi

### Execução Automatizada

1. Conecte o tablet via USB ou Wi-Fi:
   ```bash
   # USB
   adb connect <IP>:5555  # ou conecte via cabo USB
   
   # Verificar conexão
   adb devices
   ```

2. Execute o script:
   ```bash
   ./scripts/debug_wifi_p2p.sh
   ```

3. O script:
   - Detecta automaticamente a conexão ADB
   - Ativa root e remonta `/system`
   - Captura o estado inicial
   - Pausa para você ativar o Wi-Fi Direct (opcional)
   - Captura logs por 15 segundos
   - Gera análise automática

### Script de Instalação de Patches

O script `scripts/wifi_p2p/install_patches.sh` instala correções com backup automático:

```bash
# Instalar com backup automático
./scripts/wifi_p2p/install_patches.sh --all

# Apenas criar backup
./scripts/wifi_p2p/install_patches.sh --backup

# Apenas instalar (sem backup)
./scripts/wifi_p2p/install_patches.sh --install

# Apenas testar interface P2P
./scripts/wifi_p2p/install_patches.sh --test

# Mostrar ajuda
./scripts/wifi_p2p/install_patches.sh --help
```

**Recomendação:** Sempre execute `--backup` primeiro para preservar as configurações atuais.

### Scripts de Recuperação

Se seu tablet já está funcionando e você quer extrair as correções aplicadas:

1. **`scripts/extract_current_state.sh`** - Extrai o estado atual do tablet
   ```bash
   ./scripts/extract_current_state.sh
   ```

2. **`scripts/compare_with_upstream.sh`** - Compara com a device tree upstream
   ```bash
   ./scripts/compare_with_upstream.sh
   ```

3. **`scripts/apply_fix.sh`** - Aplica as correções recuperadas
   ```bash
   ./scripts/apply_fix.sh --apply
   ```

### Próximos Passos

1. **Verificar conexão ADB:**
   ```bash
   adb devices
   ```

2. **Conecte o tablet via USB ou Wi-Fi:**
   ```bash
   adb connect <IP>:5555  # Wi-Fi
   # Ou conecte via cabo USB
   ```

3. **Execute o script de diagnóstico:**
   ```bash
   ./scripts/debug_wifi_p2p.sh
   ```

4. **Analise os resultados em `docs/en/WIFI_P2P.md`**
   - Identifique AVC denied
   - Verifique erros do wpa_supplicant
   - Analise o status da interface P2P

5. **Aplique correções em `patches/wifi_p2p/`**
   - Patches de configuração
   - Políticas SELinux
   - Scripts de init

## Arquivos de Patch Disponíveis

| Arquivo | Descrição | Status |
|---------|-----------|--------|
| `patches/wifi_p2p/wifi_configs/wpa_supplicant_overlay.conf` | Configurações comuns de Wi-Fi | ✅ Pronto |
| `patches/wifi_p2p/wifi_configs/p2p_supplicant_overlay.conf` | Configurações específicas de P2P | ✅ Pronto |
| `patches/wifi_p2p/sepolicy/wifi_p2p.te` | Políticas SELinux | ✅ Pronto |
| `patches/wifi_p2p/init/init.sc8830.rc.patch` | Patch de script init | ✅ Pronto |

> **Nota:** Substitua as configurações com base nos logs do seu dispositivo após executar o script de diagnóstico.

---

## Status de Hardware Restante
- [ ] Certificados SSL Modernos (`ISRG Root X1`) e ajuste de ZRAM
- [ ] Câmeras (`libcamoem.so` / `camera.sc8830.so`) - *Requer shims KitKat -> Nougat/Oreo*
- [ ] Aceleração de vídeo / Gravação de tela (OMX / Mali-400)

## Estrutura do Repositório

```
├── README.md                          # Este arquivo
├── README_EN.md                     # Documentação em inglês
├── README_PT.md                     # Documentação em português
├── LICENSE                            # Licença MIT
├── scripts/
│   ├── debug_wifi_p2p.sh              # Ponto de entrada (wrapper)
│   ├── install_patches.sh             # Instalador de patches com backup
│   ├── test_connection.sh             # Script de teste de conexão
│   ├── test_patches.sh                # Script de testes
│   ├── extract_current_state.sh       # Bash: Extração do estado do tablet
│   ├── clone_upstream.py              # Python: Clonagem upstream
│   ├── analyze_diff.py                # Python: Análise de diff
│   ├── apply_fix.sh                   # Bash: Aplicação de correções
│   └── wifi_p2p/                      # Módulos organizados (Clean Code)
│       ├── config.sh                  # Variáveis de configuração
│       ├── logger.sh                  # Funções de log
│       ├── adb_helper.sh              # Funções auxiliares ADB
│       ├── wifi_capture.sh            # Funções de captura Wi-Fi
│       ├── p2p_diagnostic.sh          # Funções de diagnóstico P2P
│       └── main.sh                    # Orquestrador principal
├── docs/
│   ├── en/                                # Documentação em inglês
│   │   ├── WIFI_P2P.md
│   │   ├── RECOVERED_FIX.md
│   │   ├── SCRIPTS_GUIDE.md
│   │   └── TEST_SUITES.md
│   ├── pt-br/                             # Documentação em português
│   │   ├── RECOVERED_FIX.md
│   │   ├── SCRIPTS_GUIDE.md
│   │   └── TEST_SUITES.md
│   └── pt/                                # Português (BR) - Referência rápida
│       ├── RECOVERED_FIX.md
│       └── SCRIPTS_GUIDE.md
├── patches/
│   └── wifi_p2p/
│       ├── wifi_configs/
│       │   ├── wpa_supplicant_overlay.conf
│       │   ├── p2p_supplicant_overlay.conf
│       │   └── README_configs.md
│       ├── sepolicy/
│       │   └── wifi_p2p.te
│       ├── init/
│       │   └── init.sc8830.rc.patch
│       └── README.md
├── logs/                                  # Logs gerados (gitignored)
│   └── .gitkeep
├── backups/                               # Backups automáticos (gitignored)
│   └── .gitkeep
└── scripts/
    ├── tests/                             # Suite de testes automatizados
    │   ├── run_all_tests.py
    │   ├── test_static_and_unit.py
    │   ├── test_integration.py
    │   ├── test_hardware_functional.py
    │   └── test_stress_and_regression.py
    └── install_git_hooks.sh              # Instalador de hooks Git
```

## Desenvolvimento

1. Faça fork deste repositório
2. Crie uma branch de feature (`git checkout -b feature/amazing-feature`)
3. Commit suas mudanças (`git commit -m 'Add amazing feature'`)
4. Envie para a branch (`git push origin feature/amazing-feature`)
5. Abra um Pull Request

## Testes

### Executar Todos os Testes
```bash
python3 tests/run_all_tests.py
```

### Executar por Categoria
```bash
# Testes Unitários e Estáticos (sem dispositivo necessário)
python3 tests/run_all_tests.py --unit

# Testes de Integração (requer conexão com dispositivo)
python3 tests/run_all_tests.py --integration

# Testes de Hardware Funcional
python3 tests/run_all_tests.py --hardware

# Testes de Estresse e Regressão
python3 tests/run_all_tests.py --stress
```

### Instalar Hooks Git
```bash
./scripts/install_git_hooks.sh
```

---

## Fluxo de Recuperação (Extrair & Comparar)

Se seu dispositivo já está funcionando e você precisa recuperar as correções aplicadas:

### Arquitetura

Seguindo os princípios de Clean Code, as responsabilidades são separadas:

**Scripts Bash (para operações ADB):**
- `scripts/extract_current_state.sh` - Extrai configuração do tablet via ADB
- `scripts/apply_fix.sh` - Aplica correções recuperadas via ADB

**Scripts Python (para análise):**
- `scripts/clone_upstream.py` - Clona device tree LineageOS 14.1
- `scripts/analyze_diff.py` - Compara e analisa diferenças

### Fluxo de Trabalho

```bash
# 1. Conecte o tablet e extraia o estado atual
./scripts/extract_current_state.sh

# 2. Clone a device tree upstream (opcional - requer git)
./scripts/clone_upstream.py

# 3. Analise as diferenças (requer gitpython para melhores resultados)
python3 scripts/analyze_diff.py

# 4. Revise o relatório gerado
cat logs/diff_report.md

# 5. Aplique as correções recuperadas (em uma instalação limpa)
./scripts/apply_fix.sh
```

---

*Feito com ♥ para a comunidade de modding Android*

---

## Idiomas / Languages

- 🇺🇸 [English README](../../README.md)
- 🇧🇷 [README em Português (BR)](README.pt-BR.md)
- 🇵🇹 [README em Português (PT)](README.pt-PT.md)
- 🇪🇸 [README en Español](README.es.md)