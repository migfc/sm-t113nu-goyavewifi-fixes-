# Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU / goyavewifi) - Correções & Engenharia Reversa

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Platform](https://img.shields.io/badge/platform-Android%207.1%20%7C%20SC8830-orange.svg)
![CLI](https://img.shields.io/badge/CLI-Python%203-blue.svg)
![CI](https://img.shields.io/badge/CI-passing-brightgreen.svg)

**Idiomas:** [EN](../../README.md) | [PT-PT](README.pt-PT.md) | [ES](README.es.md)

## Sobre

Ferramenta de engenharia reversa e patches para o **Samsung Galaxy Tab E 7.0 Wi-Fi** (SM-T113NU, codinome `goyavewifi`), executando Spreadtrum SC8830 / Android 7.1. O projeto diagnostica falhas de Wi-Fi Direct (P2P), extrai blobs proprietários e aplica patches assistidos por IA para ROMs customizadas (LineageOS 14.1 / 15.1).

## Matriz de Compatibilidade de Hardware

| Subsistema | Status |
|------------|--------|
| Boot / TWRP 3.0.2-0 / LineageOS 14.1 | Funcionando |
| Wi-Fi / Bluetooth / Áudio / GPS | Funcionando |
| Wi-Fi Direct (P2P) | Corrigido |
| Certificados SSL modernos (ISRG Root X1) | Em Progresso |
| ZRAM tuning | Em Progresso |
| Câmeras (`libcamoem.so`) | Limitação de Hardware |
| Aceleração de vídeo / Gravação de tela | Limitação de Hardware |

## Pré-requisitos

- Linux (testado em Ubuntu/Debian)
- `adb` (Android Debug Bridge) instalado e no PATH
- `python3` (3.8+)
- Regras udev para dispositivos Samsung (opcional, para acesso USB sem sudo)

```bash
# Clone
git clone https://github.com/migfc/sm-t113nu-goyavewifi-fixes-.git
cd sm-t113nu-goyavewifi-fixes-

# Verificar conexão com o dispositivo
./bin/goyave-cli status
```

## Uso

```bash
# Status do dispositivo
./bin/goyave-cli status

# Coletar diagnósticos
./bin/goyave-cli debug wifi-p2p

# Criar backup
./bin/goyave-cli backup --tag "antes-da-correcao"

# Instalar correção Wi-Fi P2P (backup automático + rollback)
./bin/goyave-cli install wifi-p2p

# Dry-run (simular)
./bin/goyave-cli install wifi-p2p --dry-run

# Restaurar backup mais recente
./bin/goyave-cli restore --latest

# Comparar com upstream
./bin/goyave-cli diff

# Executar testes
./bin/goyave-cli test --unit
```

## Segurança e Rollback Automático

Todo comando `install` cria um pré-backup com:
- Hashes SHA-256 para verificação de integridade
- Permissões de arquivo, propriedade e contextos SELinux
- Manifesto JSON para rastreamento

Se a verificação de saúde pós-instalação falhar, o sistema restaura automaticamente o estado pré-instalação. Use `--dry-run` para simular qualquer operação sem modificar o dispositivo.

## Documentação

- [Arquitetura](../../docs/ARCHITECTURE.md)
- [Especificações de Hardware](../../docs/HARDWARE_SPECS.md)
- [Guia Wi-Fi P2P](../../docs/WIFI_P2P.md)
- [Contribuição](../../CONTRIBUTING.md)
- [Changelog](../../CHANGELOG.md)

## Licença

MIT - veja [LICENSE](../../LICENSE).