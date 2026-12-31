# CAN to UART adapter

A compact CAN to UART adapter board based on the STM32G431, designed in KiCad 10.

![Assembled board, top view](docs/images/pcb-top.jpg)

This repository contains the hardware. The firmware is developed separately in
[can_adapter_fw](https://github.com/macarm86/can_adapter_fw): a DroneCAN node on
FreeRTOS that simulates a smart battery, with a UART console to control it and
monitor the CAN bus.

## Specifications

| | |
|---|---|
| MCU | STM32G431KBT6 (Cortex-M4F, 16 MHz crystal) |
| CAN transceiver | TJA1051T/3 |
| UART | 3.3 V logic |
| Power | 24 V nominal, stepped down to 5 V (LMR16006X) and 3.3 V (MCP1703A) |
| Protection | Resettable fuse, TVS and reverse-polarity diode on the input; ESD protection on CAN and UART |
| Board | 41.4 × 21.1 mm, 2 layers, 1.6 mm |

**Tested with:** 24 V supply, CAN at 1 Mbit/s, UART at 115200 baud.

## Connectors

**J1: power and CAN** (Molex CLIK-Mate 502386-0470)

| Pin | Signal |
|---|---|
| 1 | VBAT (24 V) |
| 2 | GND |
| 3 | CAN H |
| 4 | CAN L |

**J2: UART** (Molex CLIK-Mate 502386-0370)

| Pin | Signal | MCU pin |
|---|---|---|
| 1 | GND | |
| 2 | RX | PA2 |
| 3 | TX | PA3 |

Signal names are from the adapter's point of view: connect RX to the TX of the
other device, and TX to its RX.

**Firmware note:** PA2 and PA3 are USART2 TX and RX by default. They are swapped
on the board to simplify routing, so the firmware must enable the USART RX/TX
pin swap (`SWAP` bit in `USART_CR2`).

**J3: SWD programming** (1×4 header, 2.54 mm)

| Pin | Signal |
|---|---|
| 1 | 3.3 V |
| 2 | GND |
| 3 | SWDIO |
| 4 | SWCLK |

**JP1: CAN termination.** Bridge the solder jumper to connect the 120 Ω
resistor between CAN H and CAN L. It is open by default.

## Repository layout

| Path | Contents |
|---|---|
| [`hardware/`](hardware) | KiCad project; open `can_adapter.kicad_pro` |
| [`hardware/3dmodels/`](hardware/3dmodels) | Simplified 3D models of J1 and J2 with their generator script ([render](docs/images/pcb-3d.jpg)) |
| [`hardware/production/`](hardware/production) | Gerbers, BOM and placement file |
| [`docs/schematic.pdf`](docs/schematic.pdf) | Schematic |

The BOM lists the design part numbers and the parts used on the assembled
boards, with LCSC codes.

## License

Copyright © 2026 Artem Makarenko.
Licensed under [CERN-OHL-P-2.0](LICENSE). Provided without warranty.
