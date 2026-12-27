"""JuniorEngrTools package bridge (additive, connectivity audit).

Slot 8, runtime cad, pin_status pin:live, protocol goldend-osai-omega/1,
rate 0.05, loopback 127.0.0.1 only, mint/socket/fetch flags False.
Submodules use ``..`` relative imports, so import them as
``JuniorEngrTools.<sub>.<mod>`` with the repos/ parent on sys.path;
importing e.g. ``calculators.bolt_analysis`` with only this repo root
on sys.path fails (relative import beyond top-level package).
"""

PROTOCOL = "goldend-osai-omega/1"
RATE = 0.05
BIND_HOST = "127.0.0.1"
PIN_STATUS = "pin:live"
SLOT = 8
RUNTIME = "cad"
FLAGS = {"mint": False, "socket": False, "fetch": False,
         "model_pull": False, "ue5_launch": False, "ml_kem": False}
