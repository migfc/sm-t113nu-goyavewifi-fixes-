# Wi-Fi P2P Patches

Este diretório contém os patches para corrigir o Wi-Fi Direct (P2P) no Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU).

## Estrutura

```
patches/wifi_p2p/
├── wifi_configs/
│   ├── wpa_supplicant_overlay.conf.patch
│   ├── p2p_supplicant_overlay.conf.patch
│   └── README_configs.md              # Documentação das configs
├── sepolicy/
│   ├── wifi_p2p.te                    # Políticas SELinux
│   └── wifi_p2p_sepolicy.patch
├── init/
│   └── init.sc8830.rc.patch           # Patches de init
└── README.md
```

## Aplicando Patches

### Configurações Wi-Fi

```bash
# Aplicar patch no sistema
adb push wpa_supplicant_overlay.conf /system/etc/wifi/
adb push p2p_supplicant_overlay.conf /system/etc/wifi/
adb shell chown 0:0 /system/etc/wifi/*.conf
adb shell chmod 644 /system/etc/wifi/*.conf
```

### SELinux

```bash
# Compilar e aplicar policy
make sepolicy
adb push sepolicy /sepolicy
# Ou usar restorecon
adb shell restorecon -R /system/etc/wifi/
```

### Init Scripts

```bash
# Aplicar mudanças em init.sc8830.rc
adb push init.sc8830.rc /etc/init/
adb shell reboot
```

## Status

- [x] wpa_supplicant_overlay.conf - Configurações baseadas em análise
- [x] p2p_supplicant_overlay.conf - Configurações P2P
- [x] wifi_p2p.te - Políticas SELinux
- [x] init.sc8830.rc.patch - Patch de inicialização

---

## Como Aplicar os Patches

### Passo 1: Preparar o dispositivo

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

### Passo 2: Aplicar configurações Wi-Fi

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

### Passo 3: Aplicar SELinux (temporário para teste)

```bash
# Desabilitar SELinux temporariamente (para teste)
adb shell setenforce 0

# Verificar se funciona
adb shell ip link show p2p0
```

### Passo 4: Testar reinicialização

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

### Passo 5: Para produção - Compilar SELinux Policy

Para uma solução definitiva, é necessário compilar e aplicar as políticas SELinux:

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