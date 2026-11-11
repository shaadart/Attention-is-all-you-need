import struct, base64
TPL = open(__file__.rsplit("/", 1)[0] + "/sfizz_template.bin", "rb").read()


def sfizz_state(path, preload=1 << 20, volume_db=0.0, voices=128):
    """sfizz 1.2 component state, laid out as Track 3's own sfizz saved it, pointing at `path`."""
    L = struct.unpack("<i", TPL[8:12])[0]
    rest = bytearray(TPL[12 + L:])
    rest[0:4] = struct.pack("<f", volume_db)
    rest[4:8] = struct.pack("<i", voices)
    rest[12:16] = struct.pack("<i", preload)
    p = path.encode() + b"\0"
    return base64.b64encode(TPL[:8] + struct.pack("<i", len(p)) + p + bytes(rest)).decode()
