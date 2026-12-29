# Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU / goyavewifi) - Correcciones & Ingeniería Inversa

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Platform](https://img.shields.io/badge/platform-Android%207.1%20%7C%20SC8830-orange.svg)
![CLI](https://img.shields.io/badge/CLI-Python%203-blue.svg)
![CI](https://img.shields.io/badge/CI-passing-brightgreen.svg)

**Idiomas:** [EN](../../README.md) | [PT-BR](README.pt-BR.md) | [PT-PT](README.pt-PT.md)

## Acerca de

Herramienta de ingeniería inversa y parches para el **Samsung Galaxy Tab E 7.0 Wi-Fi** (SM-T113NU, nombre en clave `goyavewifi`), ejecutando Spreadtrum SC8830 / Android 7.1. El proyecto diagnostica fallos de Wi-Fi Direct (P2P), extrae blobs propietarios y aplica parches asistidos por IA para ROMs personalizadas (LineageOS 14.1 / 15.1).

## Matriz de Compatibilidad de Hardware

| Subsistema | Estado |
|------------|--------|
| Boot / TWRP 3.0.2-0 / LineageOS 14.1 | Funcionando |
| Wi-Fi / Bluetooth / Audio / GPS | Funcionando |
| Wi-Fi Direct (P2P) | Corregido |
| Certificados SSL modernos (ISRG Root X1) | En Progreso |
| ZRAM tuning | En Progreso |
| Cámaras (`libcamoem.so`) | Limitación de Hardware |
| Aceleración de vídeo / Grabación de pantalla | Limitación de Hardware |

## Requisitos Previos

- Linux (probado en Ubuntu/Debian)
- `adb` (Android Debug Bridge) instalado y en PATH
- `python3` (3.8+)
- Reglas udev para dispositivos Samsung (opcional, para acceso USB sin sudo)

```bash
# Clonar
git clone https://github.com/migfc/sm-t113nu-goyavewifi-fixes-.git
cd sm-t113nu-goyavewifi-fixes-

# Verificar conexión con el dispositivo
./bin/goyave-cli status
```

## Uso

```bash
# Estado del dispositivo
./bin/goyave-cli status

# Recopilar diagnósticos
./bin/goyave-cli debug wifi-p2p

# Crear copia de seguridad
./bin/goyave-cli backup --tag "antes-de-correccion"

# Instalar corrección Wi-Fi P2P (backup automático + rollback)
./bin/goyave-cli install wifi-p2p

# Dry-run (simular)
./bin/goyave-cli install wifi-p2p --dry-run

# Restaurar última copia de seguridad
./bin/goyave-cli restore --latest

# Comparar con upstream
./bin/goyave-cli diff

# Ejecutar pruebas
./bin/goyave-cli test --unit
```

## Seguridad y Rollback Automático

Cada comando `install` crea una copia de seguridad previa con:
- Hashes SHA-256 para verificación de integridad
- Permisos de archivo, propiedad y contextos SELinux
- Manifiesto JSON para seguimiento

Si la verificación de salud posterior a la instalación falla, el sistema restaura automáticamente el estado previo. Use `--dry-run` para simular cualquier operación sin modificar el dispositivo.

## Documentación

- [Arquitectura](../../docs/ARCHITECTURE.md)
- [Especificaciones de Hardware](../../docs/HARDWARE_SPECS.md)
- [Guía Wi-Fi P2P](../../docs/WIFI_P2P.md)
- [Contribución](../../CONTRIBUTING.md)
- [Changelog](../../CHANGELOG.md)

## Licencia

MIT - ver [LICENSE](../../LICENSE).