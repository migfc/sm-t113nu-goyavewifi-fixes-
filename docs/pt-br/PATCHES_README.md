# Patches Wi-Fi P2P

Este diretório contém patches para corrigir o Wi-Fi Direct (P2P) no Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU).

## Estrutura

```
patches/wifi_p2p/
├── wifi_configs/
│   ├── wpa_supplicant_overlay.conf
│   ├── p2p_supplicant_overlay.conf
│   └── README_configs.md              # Documentação das configs
├── sepolicy/
│   └── wifi_p2p.te                    # Políticas SELinux
└── init/
    └── init.sc8830.rc.patch           # Patches de init
```

## Aplicando Patches

### Configurações Wi-Fi

```bash
# Aplicar arquivos de configuração
adb push patches/wifi_p2p/wifi_configs/wpa_supplicant_overlay.conf /system/etc/wifi/
adb push patches/wifi_p2p/wifi_configs/p2p_supplicant_overlay.conf /system/etc/wifi/
adb shell chown 0:0 /system/etc/wifi/*.conf
adb shell chmod 644 /system/etc/wifi/*.conf
```

### SELinux

```bash
# Para teste: desabilitar temporariamente
adb shell setenforce 0

# Para produção: compilar policy (ver Passo 5)
```

## Status

- [x] wpa_supplicant_overlay.conf - Configurações baseadas em análise
- [x] p2p_supplicant_overlay.conf - Configurações P2P
- [x] wifi_p2p.te - Políticas SELinux
- [x] init.sc8830.rc.patch - Patch de inicialização

---

## Como Aplicar os Patches

### Passo 1: Preparar o Dispositivo

```bash
# Conectar via ADB (USB ou Wi-Fi)
adb connect <IP>:5555

# Verificar conexão
adb devices

# Habilitar root (se necessário)
adb root
sleep 2

# Remontar /system em modo RW
adb remount
# Ou alternativamente:
adb shell setenforce 0
```

### Passo 2: Aplicar Configurações Wi-Fi

```bash
# Aplicar wpa_supplicant_overlay.conf
adb push patches/wifi_p2p/wifi_configs/wpa_supplicant_overlay.conf /system/etc/wifi/
adb shell chown 0:0 /system/etc/wifi/wpa_supplicant_overlay.conf
adb shell chmod 644 /system/etc/wifi/wpa_supplicant_overlay.conf

# Aplicar p2p_supplicant_overlay.conf
adb push patches/wifi_p2p/wifi_configs/p2p_supplicant_overlay.conf /system/etc/wifi/
adb shell chown 0:0 /system/etc/wifi/p2p_supplicant_overlay.conf
adb shell chmod 644 /system/etc/wifi/p2p_supplicant_overlay.conf
```

### Passo 3: Testar SELinux (temporário)

```bash
# Desabilitar SELinux para teste
adb shell setenforce 0

# Verificar se funciona
adb shell ip link show p2p0
```

### Passo 4: Testar Reinicialização

```bash
# Reiniciar serviços Wi-Fi
adb shell stop wpa_supplicant
adb shell stop netd
sleep 2
adb shell start netd
adb shell start wpa_supplicant
sleep 3

# Verificar status
adb shell ip addr show wlan0
adb shell ip link show p2p0
```

### Passo 5: Produção - Compilar SELinux Policy

Para uma solução definitiva, compile e aplique as políticas SELinux:

```bash
# No ambiente de build do LineageOS:
# 1. Adicionar wifi_p2p.te ao diretório sepolicy
# 2. Compilar:
source build/envsetup.sh
lunch lineage_goyave_userdebug
make sepolicy

# 3. Aplicar:
adb push out/target/product/goyave/system/etc/selinux/plat_sepolicy.cil /system/etc/selinux/
adb shell restorecon -R /system/etc/selinux/
adb shell reboot
```