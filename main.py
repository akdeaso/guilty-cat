#!/usr/bin/env python3
"""Tulis gambar entry guilty-cat ke direktori output.

Gambarnya (entry.png di samping file ini): kucing oranye besar duduk di
samping mug kopi yang baru tumbang dan kopinya tumpah, menunjuk menuduh
ikan mas kecil di mangkuknya — padahal kaki penunjuknya sendiri meneteskan
kopi dan ikan itu menatap kaget. Tanpa teks.

Kenapa PNG: output wajib bernama entry.png dan reader server menolak byte
JPEG di balik nama .png ("entry.png is not readable"), meski aturan bounty
menyebut PNG/JPEG. Jadi aset yang dikirim adalah PNG sungguhan: gambar yang
sama dikuantisasi 256 warna (MEDIANCUT) supaya muat di gerbang 1 MiB —
PNG lossless penuhnya 1.604.090 byte, versi kuantisasi ini 485.448 byte.

Script ini hanya pustaka standar: memvalidasi entry.png sebagai PNG utuh
di dalam gerbang bounty (maks 1024x1024, maks 1 MiB), lalu menyalin
byte-nya persis ke entry.png di $MAKEFUN_OUTPUT_DIR (atau /output) secara
atomik. Deterministik: setiap run menulis byte yang sama.

Output wajib world-readable (entry.png 0o644, direktori output 0o755):
reader grader make.fun berjalan sebagai user lain, dan tempfile.mkstemp
membuat file temp dengan mode 0600 — tanpa chmod sebelum os.replace,
output tidak terbaca grader ("entry.png is not readable").
"""

import binascii
import os
import struct
import sys
import tempfile
from pathlib import Path

MAX_BYTES = 1_048_576
MAX_DIM = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Jalan menyusuri chunk PNG sampai IEND, kembalikan (lebar, tinggi).

    Menolak file terpotong atau rusak: signature harus persis, chunk
    pertama harus IHDR (13 byte) dengan dimensi 1..1024, setiap chunk
    harus muat utuh beserta CRC-nya yang cocok, harus ada IDAT, dan
    IEND (0 byte) harus berakhir tepat di akhir file — tidak boleh ada
    byte sisa sesudahnya.
    """
    if len(data) < len(PNG_SIGNATURE) or data[:8] != PNG_SIGNATURE:
        raise ValueError("entry.png bukan PNG (signature hilang)")
    pos = 8
    dims = None
    saw_idat = False
    first = True
    while True:
        # Header chunk: panjang(4) + tipe(4); lalu data + CRC(4).
        if pos + 8 > len(data):
            raise ValueError("chunk PNG terpotong (header hilang, IEND tak tercapai)")
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        chunk_type = data[pos + 4:pos + 8]
        if length > 0x7FFF_FFFF:
            raise ValueError(f"panjang chunk PNG tidak sah di offset {pos}")
        if not all(65 <= b <= 90 or 97 <= b <= 122 for b in chunk_type):
            raise ValueError(f"tipe chunk PNG tidak sah di offset {pos}")
        end = pos + 8 + length
        if end + 4 > len(data):
            raise ValueError(f"chunk PNG {chunk_type!r} terpotong di offset {pos}")
        payload = data[pos + 8:end]
        (crc_stored,) = struct.unpack(">I", data[end:end + 4])
        if binascii.crc32(chunk_type + payload) & 0xFFFF_FFFF != crc_stored:
            raise ValueError(f"CRC chunk PNG {chunk_type!r} tidak cocok")
        if first:
            if chunk_type != b"IHDR" or length != 13:
                raise ValueError("chunk pertama PNG bukan IHDR 13 byte")
            width, height = struct.unpack(">II", payload[:8])
            if not (1 <= width <= MAX_DIM and 1 <= height <= MAX_DIM):
                raise ValueError(f"entry.png {width}x{height}, di luar 1024x1024")
            dims = (width, height)
            first = False
        elif chunk_type == b"IHDR":
            raise ValueError("PNG punya IHDR kedua")
        if chunk_type == b"IDAT":
            saw_idat = True
        pos = end + 4
        if chunk_type == b"IEND":
            if length != 0:
                raise ValueError("chunk IEND PNG tidak kosong")
            if pos != len(data):
                raise ValueError("byte sisa sesudah IEND PNG")
            break
    if dims is None:
        raise ValueError("entry.png tidak punya IHDR")
    if not saw_idat:
        raise ValueError("entry.png tidak punya data gambar (IDAT)")
    return dims



def main() -> int:
    here = Path(__file__).resolve().parent
    data = (here / "entry.png").read_bytes()
    if not data or len(data) > MAX_BYTES:
        raise ValueError(f"entry.png {len(data)} byte, di luar gerbang 1 MiB")
    width, height = png_dimensions(data)

    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(out, 0o755)  # grader user lain harus bisa menelusuri output
    except OSError:
        pass
    fd, tmp = tempfile.mkstemp(dir=out, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())  # byte temp tahan crash sebelum rename
        # mkstemp memberi mode 0600; reader grader user lain tidak bisa
        # membacanya. Output wajib world-readable: chmod sebelum rename.
        os.chmod(tmp, 0o644)
        os.replace(tmp, out / "entry.png")
        # Fsync direktori supaya rename itu sendiri tahan crash; di
        # filesystem yang tidak mendukungnya, rename tetap sudah sah.
        try:
            dir_fd = os.open(out, os.O_RDONLY)
            try:
                os.fsync(dir_fd)
            finally:
                os.close(dir_fd)
        except OSError:
            pass
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
    if (out / "entry.png").read_bytes() != data:
        raise ValueError("entry.png tertulis tidak sama dengan sumber")
    print(f"wrote {out / 'entry.png'} ({len(data)} bytes, {width}x{height})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
