# Samsung Galaxy Tab E 7.0 Wi-Fi (SM-T113NU / goyavewifi) - Fixes & Reverse Engineering

Projeto focado em diagnóstico, engenharia reversa de blobs proprietários (Spreadtrum SC8830 / Android 4.4.4 `KTU84P.T113NUUBU0AQB1`) e desenvolvimento de patches assistidos por IA para ROMs customizadas (LineageOS 14.1 / 15.1).

## Status Atual do Hardware
- [x] Boot / TWRP 3.0.2-0 / LineageOS 14.1
- [x] Wi-Fi / Bluetooth / Áudio / GPS
- [ ] Wi-Fi Direct (P2P) - *Em investigação (SELinux / wpa_supplicant)*
- [ ] Certificados SSL modernos (`ISRG Root X1`) e tuning de ZRAM
- [ ] Câmeras (`libcamoem.so` / `camera.sc8830.so`) - *Requer shims KitKat -> Nougat/Oreo*
- [ ] Aceleração de vídeo / Gravação de tela (OMX / Mali-400)
