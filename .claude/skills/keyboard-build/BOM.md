# BOM

One table for the **whole keyboard** (both halves). Columns: part, quantity (plus spares to the pack size), what to search the shop for, and notes. Add the PCB as its own line, ordered from the fab.

Search terms that find the right part on AliExpress:

| Part | Search |
|---|---|
| XIAO nRF52840 | `Seeed XIAO nRF52840` (the plain one, genuine Seeed: the bottom-pad positions matter) |
| Choc v1 switches | `Kailh choc low profile switch` (v1 = PG1350; not v2, not mini) |
| Choc hot-swap sockets | `Kailh choc hotswap socket PG1350` |
| Choc keycaps | `MBK keycaps choc` / `CFX choc keycaps` |
| LiPo | `752025 lipo 250mah JST PH 2.0` (size + capacity + plug) |
| Battery socket | `JST PH 2.0 2P SMD horizontal` (S2B-PH-SM4-TB) |
| Power switch | `MSK-12C02 SMD slide switch` |
| Magnets | `6x2mm N52 neodymium magnet` |
| Screws | `M2x5 self tapping screw pan head` |

Always include:

- **Battery polarity:** cheap cells ship with either. Check against the silkscreen `+` with a multimeter, and swap the crimps if needed.
- **Magnet polarity:** each half's magnets face out with opposite poles.
- **Assembly order:** the face the parts go on → jumpers → MCU (tack, then the castellations, then feed the plated holes) → power and battery parts → sockets → test with tweezers → case.
- **Printing:** floor-down, no supports, about 60 g of PLA/PETG.
