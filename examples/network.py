"""Networks: a UDP datagram with a QUIC packet, opened layer by layer."""
from plainfig import figure

# Sizes in bytes. A QUIC packet with a short header, as it is used after the handshake (RFC 9000),
# with a DATAGRAM frame (RFC 9221).
ACK = [1, 2, 2, 1, 1]                                            # type, largest acknowledged, delay, range count, first range
STREAM = [1, 1, 4, 2, 755]                                       # type, stream ID, offset, length, data
DATAGRAM = [("type 0x31", 1), ("length", 2), ("data of the application", 400)]
FRAMES = [("ACK", sum(ACK)), ("STREAM", sum(STREAM)), ("DATAGRAM", sum(n for _, n in DATAGRAM))]
QUIC = [("first byte", 1), ("connection ID", 8), ("packet number", 2), ("encrypted payload", sum(n for _, n in FRAMES)), ("tag", 16)]
IP = [("IPv4 header", 20), ("UDP header", 8), ("UDP payload: one QUIC packet", sum(n for _, n in QUIC))]


@figure("quic-packet", "QUIC packet, opened layer by layer",
        f"An IPv4 packet holds a UDP datagram, whose payload of {IP[2][1]} bytes is one QUIC packet. The QUIC packet has a first byte, a connection ID of 8 bytes, a packet number of 2 bytes, an encrypted payload of {QUIC[3][1]} bytes and a tag of 16 bytes. "
        f"The first byte has the bits 0, 1, S, R, R, K, P, P. The payload holds an ACK frame of {FRAMES[0][1]} bytes, a STREAM frame of {FRAMES[1][1]} bytes and a DATAGRAM frame of {FRAMES[2][1]} bytes. "
        "The DATAGRAM frame has a type, a length and 400 bytes of data.",
        "Grey: hidden from everyone between the two ends. The payload is encrypted, and a mask hides the packet number and five bits of the first byte. The frames are shown after decryption. "
        "First byte: 0 short header, 1 fixed, S spin bit, R reserved, K key phase, P length of the packet number. The tag shows whether anybody has changed the packet. "
        "QUIC sends lost STREAM data again, but not lost DATAGRAM data. Example sizes, not to scale.")
def _(f):
    H = 46
    assert IP[2][1] == 1200

    def row(x, y, parts, widths, grey=()):
        """Fields side by side, with their sizes. Returns the left and right edge of each."""
        edges = []
        for (name, n), w in zip(parts, widths, strict=True):
            f.box(x, y, w, H, name, f"{n} byte" + "s" * (n != 1), cls="bar" if name in grey else "wave")
            edges.append((x, x + w))
            x += w
        return edges

    def opened(edge, y, x0, x1, y1):
        """Dashed lines from a field to the row that shows its content."""
        for a, b in zip(edge, (x0, x1)):
            f.line((a, y + H), (b, y1), cls="guide")

    y = [0, 94, 200, 306]
    right = 744
    for k, s in enumerate(("IP packet", "QUIC packet")):
        f.text(92, y[k] + H / 2 + 5, s, "end", "name")
    ip = row(104, y[0], IP, (110, 110, 420))
    quic = row(104, y[1], QUIC, (90, 118, 124, 234, 74), ("packet number", "encrypted payload"))
    opened(ip[2], y[0], 104, right, y[1])

    for i, s in enumerate("01SRRKPP"):                           # the mask covers the five low bits
        f.box(24 * i, y[2], 24, H, s, cls="bar" if i > 2 else "wave")
    opened(quic[0], y[1], 0, 192, y[2])
    f.text(0, y[2] + H + 22, "bits of the first byte", "start", "name")

    frames = row(284, y[2], FRAMES, (100, 200, 160))
    opened(quic[3], y[1], 284, right, y[2])
    f.text(284, y[2] + H + 22, "frames", "start", "name")
    row(284, y[3], DATAGRAM, (100, 90, 270))
    opened(frames[2], y[2], 284, right, y[3])
    f.text(272, y[3] + H / 2 + 5, "DATAGRAM frame", "end", "name")
