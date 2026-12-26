"""Read native 0.1 mm DA-VSV Y-90 kernels. MIT license, see LICENSE-CODE."""
from pathlib import Path
import argparse
import csv
import hashlib
import shutil
import tempfile
import zipfile

import numpy as np

INDEX = Path(__file__).with_name("native_index.csv")


def lookup(material_id):
    """Return one catalog row. The material ID is the project ID, independent of HU."""
    with INDEX.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["material_id"] == str(material_id):
                return row
    raise ValueError(f"Unknown material ID {material_id}. Expected 1 to 269.")


def _verify(path, expected):
    sha = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b""):
            sha.update(block)
    if sha.hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}")


def unpack(material_id, archive_dir=".", out_dir="."):
    """Verify and extract a single ZIP into its own new folder, returning its path."""
    r = lookup(material_id)
    src = Path(archive_dir) / r["archive"]
    dst = Path(out_dir) / src.stem
    if dst.exists():
        raise FileExistsError(f"{dst} exists. Use load() to reopen an extracted kernel.")
    if src.stat().st_size != int(r["archive_bytes"]):
        raise ValueError(f"Unexpected archive length for {src.name}")
    _verify(src, r["archive_sha256"])
    dst.parent.mkdir(parents=True, exist_ok=True)
    names = [r["header_file"], r["raw_file"], "SHA256SUMS", "LICENSE-DATA.md"]
    if any(Path(name).name != name for name in names):
        raise ValueError("Invalid member name")
    with tempfile.TemporaryDirectory(dir=dst.parent) as tmp, zipfile.ZipFile(src) as z:
        if sorted(z.namelist()) != sorted(names):
            raise ValueError("Unexpected ZIP members")
        folder = Path(tmp) / src.stem
        folder.mkdir()
        for name in names:
            with z.open(name) as f, (folder / name).open("xb") as g:
                shutil.copyfileobj(f, g, 4 * 1024 * 1024)
        for kind in ("header", "raw"):
            _verify(folder / r[kind + "_file"], r[kind + "_sha256"])
        folder.rename(dst)
    return dst


def load(material_id, folder, verify=True):
    """Return a read-only NumPy memory map [z,y,x] in mGy/(MBq s) and xyz spacing in mm."""
    r = lookup(material_id)
    header = Path(folder) / r["header_file"]
    raw = Path(folder) / r["raw_file"]
    _verify(header, r["header_sha256"])
    n = int(r["edge_voxels"])
    if raw.stat().st_size != 4 * n**3:
        raise ValueError("Unexpected RAW length")
    if verify:
        _verify(raw, r["raw_sha256"])
    data = np.memmap(raw, mode="r", dtype="<f4", shape=(n, n, n))
    if float(data[n // 2, n // 2, n // 2]) != float(r["center_mGy_per_MBq_s"]):
        raise ValueError("Unexpected value at the origin")
    return data, (float(r["spacing_mm"]),) * 3


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("material_id", type=int)
    parser.add_argument("--archives", default=".", help="Folder containing the downloaded ZIP")
    parser.add_argument("--out", default=".", help="Parent of the per-material extraction folder")
    args = parser.parse_args()
    row = lookup(args.material_id)
    target = Path(args.out) / Path(row["archive"]).stem
    if target.exists():
        array, spacing = load(args.material_id, target)
    else:
        unpack(args.material_id, args.archives, args.out)
        array, spacing = load(args.material_id, target, verify=False)
    mid = tuple(n // 2 for n in array.shape)
    print(row["material"], array.shape, spacing, "mm")
    print("Center", float(array[mid]), "mGy/(MBq s)")
