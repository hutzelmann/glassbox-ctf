"""Read addresses out of the built binary of a native challenge, the way its
solution.md does with nm, objdump or ROPgadget, so the tests never hard-code
an address. Python standard library only."""
import struct

SHT_SYMTAB = 2
SHF_EXECINSTR = 0x4


def _sections(data):
    """The section headers of a little-endian 64-bit ELF, as
    (type, flags, addr, offset, size, link, entsize) tuples."""
    if data[:4] != b"\x7fELF" or data[4] != 2 or data[5] != 1:
        raise ValueError("not a little-endian 64-bit ELF")
    shoff, = struct.unpack_from("<Q", data, 0x28)
    entsize, count = struct.unpack_from("<HH", data, 0x3a)
    sections = []
    for i in range(count):
        name, kind, flags, addr, offset, size, link, info, align, entry = \
            struct.unpack_from("<IIQQQQIIQQ", data, shoff + i * entsize)
        sections.append((kind, flags, addr, offset, size, link, entry))
    return sections


def _name(table, offset):
    end = table.find(b"\0", offset)
    return table[offset:end]


def symbol_addr(data, name):
    """The virtual address of a named symbol, or None."""
    sections = _sections(data)
    name = name.encode()
    for kind, flags, addr, offset, size, link, entry in sections:
        if kind != SHT_SYMTAB:
            continue
        strtab = sections[link]
        strings = data[strtab[3]:strtab[3] + strtab[4]]
        for off in range(offset, offset + size, entry or 24):
            if _name(strings, struct.unpack_from("<I", data, off)[0]) == name:
                return struct.unpack_from("<Q", data, off + 8)[0]
    return None


def string_addr(data, needle):
    """The virtual address of the first occurrence of a byte string, or None."""
    off = data.find(needle + b"\0")
    if off < 0:
        off = data.find(needle)
    if off < 0:
        return None
    for kind, flags, addr, offset, size, link, entry in _sections(data):
        if addr and offset <= off < offset + size:
            return addr + off - offset
    return None


def gadget_addr(data, needle):
    """The address of the first occurrence of gadget bytes in an executable
    section, or None."""
    for kind, flags, addr, offset, size, link, entry in _sections(data):
        if not flags & SHF_EXECINSTR:
            continue
        pos = data.find(needle, offset, offset + size)
        if pos >= 0:
            return addr + pos - offset
    return None


def little_endian(value):
    """An address as it goes into a payload."""
    return struct.pack("<Q", value)
