"""Headers, 32 bits to a row: PCI configuration space and IPv4."""
from plainfig import figure

BIT, ROW, WIDTH = 20, 30, 32


def header(f, rows, left_bit):
    """Rows of (offset, [(field, bits), ...]) from the left, to scale. left_bit: number of the bit at the left, 31 or 0. A field without a name is reserved."""
    for byte in range(4):
        for i, anchor, dx in ((8 * byte, "start", 3), (8 * byte + 7, "end", -3)):
            f.text(BIT * (i + (anchor == "end")) + dx, -8, str(abs(left_bit - i)), anchor, "small")
    f.text(-12, -8, "byte", "end", "small")
    for k, (offset, fields) in enumerate(rows):
        assert sum(n for _, n in fields) == WIDTH, f"row {offset} does not have {WIDTH} bits"
        f.text(-12, k * ROW + 20, offset, "end", "num")
        x = 0
        for name, n in fields:
            f.box(x, k * ROW, n * BIT, ROW, name or "reserved", cls="wave" if name else "bar")
            x += n * BIT


PCI = [[("Device ID", 16), ("Vendor ID", 16)],
       [("Status", 16), ("Command", 16)],
       [("Class code", 24), ("Revision ID", 8)],
       [("BIST", 8), ("Header type", 8), ("Latency timer", 8), ("Cache line size", 8)],
       *([(f"Base address register {i}", 32)] for i in range(6)),
       [("CardBus CIS pointer", 32)],
       [("Subsystem ID", 16), ("Subsystem vendor ID", 16)],
       [("Expansion ROM base address", 32)],
       [("", 24), ("Capabilities pointer", 8)],
       [("", 32)],
       [("Max latency", 8), ("Min grant", 8), ("Interrupt pin", 8), ("Interrupt line", 8)]]
assert len(PCI) == 16, "the header has 64 bytes"


@figure("pci-config", "PCI configuration space: header of a device",
        "Sixteen rows of 32 bits, bit 31 at the left, at the offsets 0x00 to 0x3C. " + " ".join(f"0x{4 * i:02X}: " + ", ".join(name or "reserved" for name, _ in row) + "." for i, row in enumerate(PCI)),
        "The first 64 bytes of the configuration space, for a normal device (header type 0). A bridge has header type 1, with other fields from 0x18 on. Bit 31 is at the left. Fields to scale. Grey: reserved.")
def _(f):
    header(f, [(f"0x{4 * i:02X}", row) for i, row in enumerate(PCI)], 31)


IPV4 = [[("Version", 4), ("IHL", 4), ("DSCP", 6), ("ECN", 2), ("Total length", 16)],
        [("Identification", 16), ("Flags", 3), ("Fragment offset", 13)],
        [("Time to live", 8), ("Protocol", 8), ("Header checksum", 16)],
        [("Source address", 32)],
        [("Destination address", 32)],
        [("Options and padding (optional)", 32)]]


@figure("ipv4-header", "IPv4 header",
        "Rows of 32 bits, bit 0 at the left. " + " ".join(f"Byte {4 * i}: " + ", ".join(f"{name} ({n} bits)" for name, n in row) + "." for i, row in enumerate(IPV4)),
        "IHL: length of the header in rows, 5 without options. DSCP and ECN were once one field, the type of service. The data follows after the last row. Bit 0 is at the left and is sent first. Fields to scale.")
def _(f):
    header(f, [(str(4 * i), row) for i, row in enumerate(IPV4)], 0)
