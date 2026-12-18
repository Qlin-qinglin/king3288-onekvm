if load mmc 0:1 0x11000000 /csi-i2c3.once; then
    if itest.l *0x11000000 == 0x43534931; then
        mw.l 0x11000000 0 1
        if fatwrite mmc 0:1 0x11000000 /csi-i2c3.once 4; then
            if load mmc 0:1 0x11000000 /csi-i2c3.once; then
                if itest.l *0x11000000 == 0; then
                    if part uuid mmc 0:2 debian_uuid; then
                        setenv bootargs "earlycon=uart8250,mmio32,0xff690000 console=ttyS2,115200n8 console=tty1 consoleblank=0 root=PARTUUID=${debian_uuid} rootwait rw"
                        if load mmc 0:1 0x12000000 /rkmpp-csi-i2c3-probe.fit; then
                            bootm 0x12000000
                        fi
                    fi
                fi
            fi
        fi
    fi
fi
if part uuid mmc 0:2 debian_uuid; then
    setenv bootargs "earlycon=uart8250,mmio32,0xff690000 console=ttyS2,115200n8 console=tty1 consoleblank=0 root=PARTUUID=${debian_uuid} rootwait rw"
    if test "${king3288_stock}" != "1"; then
        if load mmc 0:1 0x12000000 /rkmpp-wdt.fit; then
            bootm 0x12000000
        fi
        if load mmc 0:1 0x12000000 /rkmpp-v11.fit; then
            bootm 0x12000000
        fi
    fi
    if load mmc 0:1 0x12000000 /debian.fit; then
        setenv bootargs "console=ttyS2,115200n8 console=tty1 consoleblank=0 root=PARTUUID=${debian_uuid} rootwait rw"
        bootm 0x12000000
    fi
fi
echo "King3288 Debian boot assets unavailable"
