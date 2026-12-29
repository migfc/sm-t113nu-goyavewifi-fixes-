# Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU / goyavewifi) - Correções e Engenharia Reversa

Projeto focado em diagnóstico, engenharia reversa de blobs proprietários (Spreadtrum SC8830 / Android 4.4.4 `KTU84P.T113NUUBU0AQB1`) e desenvolvimento de patches assistidos por IA para ROMs customizadas (LineageOS 14.1 / 15.1).

## Status Atual do Hardware

- [x] Boot / TWRP 3.0.2-0 / LineageOS 14.1
- [x] Wi-Fi / Bluetooth / Áudio / GPS
- [x] Wi-Fi Direct (P2P) - *Configurações e patches preparados*
- [ ] Certificados SSL modernos (`ISRG Root X1`) e tuning de ZRAM
- [ ] Câmeras (`libcamoem.so` / `camera.sc8830.so`) - *Requer shims KitKat -> Nougat/Oreo*
- [ ] Aceleração de vídeo / Gravação de tela (OMX / Mali-400)

## Status Wi-Fi Direct (P2P)

### Script de Diagnóstico

O script `scripts/debug_wifi_p2p.sh` coleta informações essenciais para identificar problemas com o Wi-Fi Direct:

```bash
# Execução padrão (15 segundos de captura)
./scripts/debug_wifi_p2p.sh

# Com duração personalizada (ex: 30 segundos)
./scripts/debug_wifi_p2p.sh 30
```

**Funcionalidades:**
- ✅ Detecção automática de conexão ADB (USB ou Wi-Fi)
- ✅ Ativação automática de `adb root`
- ✅ Captura de logs filtrados do Android e kernel
- ✅ Extração automática de arquivos de configuração
- ✅ Análise automática de AVC denied (SELinux)
- ✅ Execução completa sem interação manual

**Durante a execução:**
- O script pausa para você abrir Configurações > Wi-Fi > Avançado > Wi-Fi Direct no tablet
- Após pressionar ENTER, captura automaticamente os logs

### Saída Gerada

Após executar o script:
- `logs/wifi_p2p_debug.log` - Logs do Android filtrados
- `logs/dmesg_wifi_p2p.log` - Logs do kernel
- `logs/wifi_configs/` - Arquivos de configuração Wi-Fi

### Execução Automática

1. Conecte o tablet via USB ou Wi-Fi:
   ```bash
   # USB
   adb connect <IP>:5555  # ou conecte via cabo USB
   
   # Verifique a conexão
   adb devices
   ```

2. Execute o script:
   ```bash
   ./scripts/debug_wifi_p2p.sh
   ```

3. O script:
   - Detecta automaticamente a conexão ADB
   - Ativa root e remonta `/system`
   - Captura estado inicial
   - Pausa para você ativar Wi-Fi Direct (se desejar)
   - Captura logs por 15 segundos
   - Gera análise automática

### Script de Instalação de Patches

O script `scripts/wifi_p2p/install_patches.sh` instala as correções com backup automático:

```bash
# Instalar com backup automático
./scripts/wifi_p2p/install_patches.sh --all

# Apenas fazer backup
./scripts/wifi_p2p/install_patches.sh --backup

# Apenas instalar (sem backup)
./scripts/wifi_p2p/install_patches.sh --install

# Apenas testar interface P2P
./scripts/wifi_p2p/install_patches.sh --test

# Mostrar ajuda
./scripts/wifi_p2p/install_patches.sh --help
```

**Recomendação:** Sempre execute `--backup` primeiro para preservar as configurações atuais.

## Scripts de Recuperação

Se o tablet já está funcionando e você deseja extrair as correções aplicadas:

### 1. Script de Extração de Estado

**`scripts/extract_current_state.sh`** - Extrai o estado atual do tablet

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
- Salva tudo em `logs/tablet_dump/`

### 2. Script de Comparação com Upstream

**`scripts/compare_with_upstream.sh`** - Compara com a device tree upstream

```bash
./scripts/compare_with_upstream.sh
```

**O que este script faz:**
- Clona a device tree `cm-14.1` (LineageOS 14.1)
- Localiza arquivos Wi-Fi relevantes
- Gera diffs entre tablet e upstream
- Salva patches em `patches/recovered_fixes/`

### 3. Script de Aplicação de Correções

**`scripts/apply_fix.sh`** - Aplica as correções recuperadas

```bash
./scripts/apply_fix.sh --apply     # Aplicar correções (com backup)
./scripts/apply_fix.sh --verify    # Verificar se correcao aplicada
./scripts/apply_fix.sh --help      # Mostrar ajuda
```

### Fluxo de Recuperação

```
1. Extrai configurações do tablet → logs/tablet_dump/
2. Compara com upstream → patches/recovered_fixes/
3. Aplica patches → tablet funcionando novamente
```

## Estrutura do Repositório

```
├── README.md                          # Este arquivo (inglês)
├── README_EN.md                       # English documentation
├── README_PT.md                       # Portuguese documentation
├── LICENSE                            # MIT License
├── scripts/
│   ├── debug_wifi_p2p.sh              # Entry point (wrapper)
│   ├── install_patches.sh             # Instalador de patches com backup
│   ├── test_connection.sh             # Script de teste de conexão
│   ├── test_patches.sh                # Suite de testes
│   ├── extract_current_state.sh       # Script de extração de estado
│   ├── compare_with_upstream.sh       # Script de comparação com upstream
│   ├── apply_fix.sh                   # Script de aplicação de fix
│   └── wifi_p2p/                      # Módulos organizados (Código Limpo)
│       ├── config.sh                  # Variáveis de configuração
│       ├── logger.sh                  # Funções de logging
│       ├── adb_helper.sh              # Funções auxiliares de ADB
│       ├── wifi_capture.sh            # Captura de dados Wi-Fi
│       ├── p2p_diagnostic.sh          # Diagnóstico P2P
│       └── main.sh                    # Orquestrador principal
├── docs/
│   ├── en/                                # English documentation
│   │   ├── WIFI_P2P.md
│   │   ├── RECOVERED_FIX.md
│   │   ├── SCRIPTS_GUIDE.md
│   │   └── TEST_SUITES.md
│   ├── pt-br/                             # Portuguese documentation
│   │   ├── RECOVERED_FIX.md
│   │   ├── SCRIPTS_GUIDE.md
│   │   └── TEST_SUITES.md
│   └── pt/                                # Portuguese (BR) - Quick Reference
│       ├── RECOVERED_FIX.md
│       ├── SCRIPTS_GUIDE.md
│       └── TEST_SUITES.md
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
├── logs/                                  # Generated logs (gitignored)
│   └── .gitkeep
├── backups/                               # Automatic backups (gitignored)
│   └── .gitkeep
└── scripts/
    ├── tests/                             # Automated test suite
    │   ├── run_all_tests.py
    │   ├── test_static_and_unit.py
    │   ├── test_integration.py
    │   ├── test_hardware_functional.py
    │   └── test_stress_and_regression.py
    └── install_git_hooks.sh              # Git hooks installer
```

## Executando Testes

### Executar todos os testes
```bash
python3 tests/run_all_tests.py
```

### Executar por categoria
```bash
# Testes unitários e estáticos
python3 tests/run_all_tests.py --unit

# Testes de integração (requer dispositivo)
python3 tests/run_all_tests.py --integration

# Testes de hardware
python3 tests/run_all_tests.py --hardware

# Testes de estresse
python3 tests/run_all_tests.py --stress
```

## Instalando Git Hooks
```bash
./scripts/install_git_hooks.sh
```

## Contribuição

1. Fork do repositório
2. Crie uma branch para sua feature (`git checkout -b feature/amazing-feature`)
3. Commit suas mudanças (`git commit -m 'Add amazing feature'`)
4. Push para a branch (`git push origin feature/amazing-feature`)
5. Abra um Pull Request

---

*Made with ♥ for the Android modding community*