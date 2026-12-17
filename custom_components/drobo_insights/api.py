"""Read-only NASD status client, independent of Home Assistant."""
from __future__ import annotations

import asyncio
from dataclasses import dataclass
import struct
import xml.etree.ElementTree as ET

PORT = 5000
MAX_MESSAGE = 1024 * 1024
SLOT_STATUS = {
    1: "critical_capacity", 2: "low_capacity", 3: "online",
    4: "relayout", 128: "empty", 129: "removed", 134: "failed",
}

class DroboError(Exception):
    """Invalid or unavailable NASD response."""

@dataclass(frozen=True)
class Slot:
    number: int
    code: int
    capacity: int
    model: str
    firmware: str
    serial: str
    errors: int | None

    @property
    def status(self) -> str:
        return SLOT_STATUS.get(self.code, "unknown")

@dataclass(frozen=True)
class Snapshot:
    serial: str
    name: str
    model: str
    firmware: str
    status: int
    total: int
    used: int
    free: int
    relayout: int
    slots: tuple[Slot, ...]
    warning_threshold: float
    critical_threshold: float

    @property
    def utilization(self) -> float | None:
        return round(100 * self.used / self.total, 2) if self.total else None

    @property
    def health(self) -> str:
        # Only known healthy status codes qualify; unfamiliar combinations
        # must not become green. Empty bays are normal, not failures.
        codes = {s.code for s in self.slots}
        if codes & {129, 134}:
            return "degraded"
        if self.relayout or 4 in codes:
            return "relayout"
        if 1 in codes or (self.utilization is not None and self.utilization >= self.critical_threshold):
            return "critical_capacity"
        if 2 in codes or (self.utilization is not None and self.utilization >= self.warning_threshold):
            return "low_capacity"
        if self.status in {32768, 98304} and codes <= {3, 128} and 3 in codes and self.total > 0:
            return "healthy"
        return "unknown"

def parse_status(payload: bytes) -> Snapshot:
    """Parse the status XML. Reject missing core fields or malformed slot lists."""
    try:
        root = ET.fromstring(payload.strip(b"\x00 \r\n\t"))
        if root.tag != "ESATMUpdate" or root.findtext("mESAUpdateSignature") != "ESAINFO":
            raise ValueError("Unexpected XML signature")
        def required(node, name):
            value = node.findtext(name)
            if not value or not value.strip():
                raise ValueError(f"Missing {name}")
            return value.strip()
        def number(node, name):
            value = int(required(node, name))
            if value < 0:
                raise ValueError(f"Negative {name}")
            return value
        def optional_number(node, name):
            return number(node, name) if node.findtext(name) not in (None, "") else None
        slots = root.find("mSlotsExp")
        if slots is None:
            raise ValueError("Missing disk slots")
        disks = tuple(sorted((
            Slot(number(s, "mSlotNumber"), number(s, "mStatus"),
                 number(s, "mPhysicalCapacity"), (s.findtext("mMake") or "").strip(),
                 (s.findtext("mDiskFwRev") or "").strip(), (s.findtext("mSerial") or "").strip(),
                 optional_number(s, "mErrorCount"))
            for s in slots
        ), key=lambda s: s.number))
        if not disks or len(disks) != number(root, "mSlotCountExp") or len({s.number for s in disks}) != len(disks):
            raise ValueError("Incomplete or duplicate slot list")
        total = number(root, "mTotalCapacityProtected")
        used = number(root, "mUsedCapacityProtected")
        free = number(root, "mFreeCapacityProtected")
        if used > total or free > total:
            raise ValueError("Invalid capacity")
        warning = number(root, "mYellowThreshold") / 100
        critical = number(root, "mRedThreshold") / 100
        if not 0 < warning <= critical <= 100:
            raise ValueError("Invalid capacity thresholds")
        return Snapshot(required(root, "mSerial").lower(), required(root, "mName"),
                        root.findtext("mModel") or "Drobo NAS", required(root, "mVersion"),
                        number(root, "mStatus"), total, used, free,
                        number(root, "mRelayoutCount"), disks, warning, critical)
    except (ET.ParseError, ValueError) as exc:
        raise DroboError(f"Invalid status response: {exc}") from exc

async def async_get_status(host: str, port: int = PORT, timeout: float = 10) -> Snapshot:
    """Connect, receive a single report, and close. Never send bytes to the NAS."""
    writer = None
    try:
        async with asyncio.timeout(timeout):
            reader, writer = await asyncio.open_connection(host, port)
            header = await reader.readexactly(16)
            if header[:8] != b"DRINASD\x00":
                raise DroboError("Unrecognized NASD header")
            size = struct.unpack(">I", header[12:16])[0]
            if not 0 < size <= MAX_MESSAGE:
                raise DroboError(f"Invalid NASD packet size: {size}")
            return parse_status(await reader.readexactly(size))
    except (OSError, TimeoutError, asyncio.IncompleteReadError) as exc:
        raise DroboError(f"NASD connection failed: {exc}") from exc
    finally:
        if writer is not None:
            writer.close()
            try:
                async with asyncio.timeout(1):
                    await writer.wait_closed()
            except (OSError, TimeoutError):
                pass
