#!/bin/sh
# Addendum 45 (A32bis). Usage: ./run_hw.sh [board_cfg]   (defaut: board/st_nucleo_f4.cfg ; Discovery F407: board/stm32f4discovery.cfg)
# Necessite openocd et une carte STM32F4 reliee en USB (ST-Link). Ne touche a rien d'autre que la flash du MCU.
CFG=${1:-board/st_nucleo_f4.cfg}
openocd -f "$CFG" -c "init; reset halt; flash write_image erase firmware.elf; reset run; sleep 20000; halt; dump_image hw_results.bin 0x20000000 1228; shutdown" 2>&1 | tee openocd_log.txt
ls -l hw_results.bin
