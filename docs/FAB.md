# Fab interop — JuniorMCE print x robotics rails

Stage250 research. Planner/record only; nothing
opens a printer, slicer, bus, or robot.
`actuate=false print_start=false wired=false`.
AS IS, not responsible. Verify independently;
if unsure, do not print, wire, cure, or run motion.

## Finding

One packet rail, many operator processes.
JuniorMCE/JuniorHome owns integer records, plane
identity, timing/power budgets, license/process
boundaries, and receipts. Slicer, printer
firmware, ROS graph, servo loop, resin process,
and robot motion stay operator/file/separate
process. Physical nodes assess held here.

Previous pulls, aligned not rewritten: Omega/Land
G-code dry-run hash only; CAD189 structured ops
and GPL worker text; FEA190; plugin192 manifest
and process boundary; MCE187 EtherCAT/CAN FD/
RS485/ROS2 layers; DEV188 proof-gated roadmap;
rails163/247 board rails; edge210 MCP/loopback;
rooms246 SceneForge bounds; protect245 held
actions and personal keys.

## Hardware read

Recorded printer: Elegoo Mars 5 Ultra, MSLA.
External manufacturer-labelled specs: build
153.36 x 77.76 x 165 mm, layer 0.01-0.2 mm,
XY 18 um, 405 nm, USB + WiFi, Chitubox named
slicer, 24V 3A supply. That is a 72W nameplate
machine domain. It is not folded into the 45W
edge envelope and not trimmed to fit it: edge
compute/sensors/rails deny-not-trim above 45W;
machine watts are labelled operator mains.
No public local API is established by this
research, so the honest rail is hashed job-file
handoff by USB or operator WiFi action, then a
receipt. Vendor cloud is held: fetch=false,
no account, no silent upload.

FDM is a different rail: 3MF/STL -> operator
slicer -> G-code -> OctoPrint/Moonraker/
PrusaLink-class host packet or serial operator
process. Those hosts are GPL/AGPL-class operator
software, never vendored into the MIT host.
Resin slice files are machine/slicer-specific,
not G-code. GLB is scene/inspect, never a direct
print job; it must pass CAD/mesh conversion and
slicing first. 3MF is the preferred design
handoff because the core spec carries units,
materials, metadata, and build items; STL stays
accepted geometry-only. Slicer project settings
remain operator-owned and receipted by hash,
not assumed portable between slicers.

## Robotics read

Layers stay separated by time constant:
ROS2/DDS planning soft, candidate 10 ms floor
in this packet; CAN FD/CANopen distributed
drives; EtherCAT servo candidate 1 ms worst
cycle+jitter; RS485 legacy/sensors; drive MCU
local kHz current loop external, physical, held.
ROS2 and CANopen stacks are Apache-class here:
interface-only, never vendored, per cull rule.
EtherCAT master/adapter is GPL-class operator
separate process. CAN FD/RS485 log parsers are
read-only first. No pore, packet, or vote is a
safety function; hardware E-stop, guarding,
risk assessment, resin PPE/ventilation, wash/
cure procedure, and thermal/UV controls are
operator domain and outside this module.

Board rails remain rails247: GPIO actives;
I2C/SPI/UART/PWM temporals; USB-C PD actives.
Sensors return as integer milli telemetry on
`mce:temporals`/`mce:actives`; bare `mce`
refused. A sensor packet may stop a workflow
record from etching; it never starts motion,
heat, UV, or a print in this module.

## IRL workflows

MSLA: CAD ops -> FEA -> 3MF -> operator resin
slicer -> hashed resin slice -> USB/WiFi operator
handoff -> print receipt -> wash/cure physical
held -> inspect -> close-linked record.
FDM: CAD ops -> 3MF -> operator slicer -> G-code
hash -> host packet -> receipt -> inspect.
Robot cell: ROS2 plan packet -> EtherCAT/CAN FD
operator adapters -> sensor telemetry receipt;
drive MCU and any motion remain held.
Each template is in `WORKFLOWS`; bench faults
cover vendor cloud, bad format flow, edge watts,
servo jitter, and incomplete physical checks.

## Suite record

6 planes os/vault/notes/media/cad/stock,
present_mask absent null never measured zero.
Dim64 trit packet, junior_absmean Winsor-P95
strict deadband, magnitude milli outside, hard
split_id, uint64 mask scorer 11dot-9ham gate-320
margin0 tie photon-held, Gaia I2_S 0x24 internal
/ MS 0x49 export-labelled, vote_mask pore
candidate deny=held not wired, summary
close=None not a record, seal once, float/bool
refused in, bools boundary only. Desktop216
telemetry row. Goldend slot28 consumed never
forked, registry 28/22, JUNIOR_SVD=0, train=false,
weights/hardware absent in this research module.

External references, labelled not vendored:
Elegoo Mars 5 Ultra bundle/spec page
https://uk.elegoo.com/products/mars-5-ultra-with-mercury-plus-v3-0-bundle
3MF core specification
https://3mf.io/wp-content/uploads/sites/55/2025/02/3MF_Core_Specification_v1.3.0.pdf
CANopen in ROS2, CiA
https://www2.can-cia.org/fileadmin/cia/documents/publications/cnlm/september_2026/cnlm_26-3_p8_integrating_canopen_devices_into_the_ros_2_ecosystem_vishnuprasad_prachandabhanu_fraunhofer.pdf

## Run

```
python3 fab.py
python3 -m unittest test_fab
```

Synthetic bench labelled; no print, motion,
accuracy, safety, or interoperability claim on
real hardware. Destined JuniorEngrTools
`fab/fab.py` + `fab/test_fab.py` + `docs/FAB.md`
on Cloud's word; JuniorHome consumes the record.
Rides pack124.
