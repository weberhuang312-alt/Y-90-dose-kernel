"""Read the distributed DA-VSV 90Y kernels directly from a grid ZIP."""
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 DA-VSV kernel library contributors
import argparse
import csv
import hashlib
import io
from pathlib import Path
import re
import zipfile
import zlib

import numpy as np

DEFAULT_GRID = "g442x442x442"
ROOT = Path(__file__).resolve().parent


def _catalog(archive, grid):
    rows = csv.DictReader(io.StringIO(archive.read("index.csv").decode("utf-8")))
    index = {}
    for row in rows:
        mid = int(row["material_id"])
        if row["grid"] != grid or mid in index or mid <= 0:
            raise ValueError("Invalid grid or material ID in index")
        index[mid] = row
    if not index:
        raise ValueError("Empty kernel archive")
    return index


def _read(archive, row):
    """Decode the little-endian compressed float32 MHA subset used here."""
    blob = archive.read(row["member"])
    if hashlib.sha256(blob).hexdigest() != row["sha256"]:
        raise ValueError("Kernel checksum mismatch")
    head, payload = blob.split(b"ElementDataFile = LOCAL\n", 1)
    fields = dict(x.split(" = ", 1) for x in head.decode("ascii").splitlines())
    for key, val in {"ElementType": "MET_FLOAT", "CompressedData": "True",
                     "BinaryDataByteOrderMSB": "False", "NDims": "3",
                     "TransformMatrix": "1 0 0 0 1 0 0 0 1"}.items():
        if fields[key] != val:
            raise ValueError(f"Unexpected MHA field {key}")
    xyz = tuple(map(int, fields["DimSize"].split()))
    spacing = tuple(map(float, fields["ElementSpacing"].split()))
    origin = tuple(map(float, fields["Offset"].split()))
    if xyz != tuple(int(row[f"size_{axis}"]) for axis in "xyz"):
        raise ValueError("Size mismatch")
    if spacing != tuple(float(row[f"spacing_{axis}_mm"]) for axis in "xyz"):
        raise ValueError("Spacing mismatch")
    if any(n <= 0 or n % 2 == 0 for n in xyz) or not np.allclose(
            origin, -(np.array(xyz) // 2) * np.array(spacing), atol=1e-9, rtol=0):
        raise ValueError("Incorrect centering")
    if row["units"] != "mGy/(MBq*s)" or int(fields["CompressedDataSize"]) != len(payload):
        raise ValueError("Invalid unit or payload size")
    data = np.frombuffer(zlib.decompress(payload), dtype="<f4").reshape(xyz[::-1])
    center = data.flat[data.size // 2]
    if not (np.isfinite(data).all() and data.min() >= 0 and data.max() == center > 0
            and float(center) == float(row["center_value"])):
        raise ValueError("Invalid dose values")
    return data, spacing


def load(material_id, grid=DEFAULT_GRID, folder=ROOT):
    """Return (dose_zyx, spacing_xyz_mm). Dose units are mGy/(MBq s)."""
    if not re.fullmatch(r"g\d{3}x\d{3}x\d{3}", grid):
        raise ValueError("Supply the grid ID from index.csv")
    with zipfile.ZipFile(Path(folder) / f"{grid}.zip") as archive:
        rows = _catalog(archive, grid)
        if material_id not in rows:
            raise KeyError(f"Material {material_id} is unavailable for {grid}")
        return _read(archive, rows[material_id])


def verify(path):
    """Check every MHA against the per-grid index and return the file count."""
    path = Path(path)
    with zipfile.ZipFile(path) as archive:
        rows = _catalog(archive, path.stem)
        members = [m for m in archive.namelist() if m.endswith(".mha")]
        if sorted(members) != sorted(row["member"] for row in rows.values()):
            raise ValueError("Archive and index disagree")
        if len(rows) != (269 if path.stem == DEFAULT_GRID else 120):
            raise ValueError("Incomplete material set")
        for row in rows.values():
            _read(archive, row)
        return len(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", nargs="*", type=Path, help="Grid ZIP files to check")
    args = parser.parse_args()
    paths = args.archives or sorted(ROOT.glob("g???x???x???.zip"))
    if not paths:
        parser.error("Place at least one grid ZIP beside davsv.py")
    for archive_path in paths:
        print(f"{archive_path.name}  {verify(archive_path)} kernels verified")
