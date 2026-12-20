#!/usr/bin/env python3
"""Tulis gambar entry guilty-cat ke direktori output.

Gambarnya (entry.jpg di samping file ini): kucing oranye besar duduk di
samping mug kopi yang baru tumbang dan kopinya tumpah, menunjuk menuduh
ikan mas kecil di mangkuknya — padahal kaki penunjuknya sendiri meneteskan
kopi dan ikan itu menatap kaget. Tanpa teks.

Script ini hanya pustaka standar: memvalidasi entry.jpg sebagai JPEG utuh
di dalam gerbang bounty (maks 1024x1024, maks 1 MiB), lalu menyalin
byte-nya persis ke entry.png di $MAKEFUN_OUTPUT_DIR (atau /output) secara
atomik. Deterministik: setiap run menulis byte yang sama.
"""

import os
import struct
import sys
import tempfile
from pathlib import Path

MAX_BYTES = 1_048_576
MAX_DIM = 1024
SOF_MARKERS = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
               0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Jalan menyusuri segmen JPEG sampai SOF, kembalikan (lebar, tinggi).

    Menolak file terpotong: setiap segmen harus muat, data scan (SOS)
    harus ada, dan file harus berakhir tepat di EOI.
    """
    if len(data) < 4 or data[:2] != b"\xff\xd8" or data[-2:] != b"\xff\xd9":
        raise ValueError("entry.jpg bukan JPEG utuh (SOI/EOI hilang)")
    pos = 2
    dims = None
    saw_scan = False
    while pos < len(data) - 1:
        if data[pos] != 0xFF:
            raise ValueError(f"penanda JPEG hilang di offset {pos}")
        marker = data[pos + 1]
        if marker == 0xFF:  # byte padding: penanda boleh didahului 0xFF berurutan
            pos += 1
            continue
        if marker == 0x00:  # byte stuffing hanya sah di dalam data scan
            raise ValueError(f"penanda JPEG tidak sah di offset {pos}")
        if marker == 0xD9:  # EOI
            break
        if marker == 0x01 or 0xD0 <= marker <= 0xD7:  # standalone
            pos += 2
            continue
        if pos + 4 > len(data):
            raise ValueError("segmen JPEG terpotong")
        (length,) = struct.unpack(">H", data[pos + 2:pos + 4])
        if length < 2 or pos + 2 + length > len(data):
            raise ValueError("panjang segmen JPEG tidak sah")
        if marker in SOF_MARKERS:
            # SOF: presisi(1) + tinggi(2) + lebar(2) + komponen(1), lalu
            # 3 byte per komponen; panjang segmen harus memuat semuanya
            # sebelum dimensi dibaca, bukan sekadar muat di file.
            if length < 8:
                raise ValueError("segmen SOF JPEG terlalu pendek untuk dimensi")
            components = data[pos + 9]
            if components < 1 or length != 8 + 3 * components:
                raise ValueError("panjang segmen SOF JPEG tidak cocok dengan komponen")
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            dims = (width, height)
        if marker == 0xDA:  # SOS: sisanya data entropy sampai EOI
            saw_scan = True
            break
        pos += 2 + length
    if dims is None:
        raise ValueError("entry.jpg tidak punya segmen SOF")
    if not saw_scan:
        raise ValueError("entry.jpg tidak punya data scan (SOS)")
    return dims


def main() -> int:
    here = Path(__file__).resolve().parent
    data = (here / "entry.jpg").read_bytes()
    if not data or len(data) > MAX_BYTES:
        raise ValueError(f"entry.jpg {len(data)} byte, di luar gerbang 1 MiB")
    width, height = jpeg_dimensions(data)
    if not (1 <= width <= MAX_DIM and 1 <= height <= MAX_DIM):
        raise ValueError(f"entry.jpg {width}x{height}, di luar 1024x1024")

    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=out, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())  # byte temp tahan crash sebelum rename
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
