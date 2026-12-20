# DA-VSV | Yttrium-90 voxel S-value kernels

**749 kernels · 269 materials · 5 voxel grids · Version 1.0.0**

This collection provides Monte Carlo–derived dose kernels for research on
density-adaptive voxel S values (DA-VSV) in ⁹⁰Y radioembolization.
Each file gives the response to a uniformly active source voxel in one
homogeneous material. Choose a grid first, then a material.

![The central plane of 90Y kernels in lung, muscle and hydroxyapatite](kernels.png)

The percentages show the fraction of the total energy in each stored 3D kernel
deposited within the source voxel. All three images show the central 11 × 11
pixels with the same color limits. Values below 10⁻⁶ mGy/(MBq·s) appear black.

## Download

Select a ZIP below and use **Download raw file**. For all five grids, use
**Code → Download ZIP** on the repository page and extract the outer ZIP once.
The reader works with the grid archives directly.

| Voxel size, x × y × z (mm) | Materials | Contents |
|---|---:|---|
| **[4.42 × 4.42 × 4.42](g442x442x442.zip)** | **269** | Complete cubic library |
| [2.21 × 2.21 × 4.42](g221x221x442.zip) | 120 | Fine in-plane grid |
| [4.42 × 4.42 × 2.21](g442x442x221.zip) | 120 | Thin slices |
| [4.42 × 4.42 × 8.84](g442x442x884.zip) | 120 | Thick slices |
| [8.84 × 8.84 × 4.42](g884x884x442.zip) | 120 | Coarse in-plane grid |

The four noncubic grids share the same subset of 120 materials. Search
[index.csv](index.csv) for an exact grid and material pair. The
[materials table](materials.csv) gives the density, history count and source
record for each simulation. The [format notes](FORMAT.md) explain the geometry,
units, finite-volume conversion, checks and limitations.

## Read a kernel

Place [davsv.py](davsv.py) beside the desired grid ZIP. Use Python 3.9 or
later with NumPy. This example loads material 73 from the cubic grid.

```python
from davsv import load

dose, spacing = load(73)
center = tuple(n // 2 for n in dose.shape)
print(dose.shape, spacing)            # (11, 11, 11) (4.42, 4.42, 4.42)
print(float(dose[center]))            # 0.6912801265716553 mGy/(MBq s)
gy_per_decay = dose.astype("float64") * 1e-9
```

Use `load(1, "g221x221x442")` for lung material 1 on the fine in-plane grid.
The returned array is in **z, y, x** order and the spacing is in **x, y, z** order.
You can also unzip each archive separately and read the MHA files with SimpleITK.

## Verify the files

Run `python davsv.py` to check all grid archives beside the script. It verifies
individual SHA-256 digests, file counts, spacing, dimensions, centering and
dose values. A complete download should report 269 kernels for the cubic grid
and 120 for each of four additional grids. [SHA256SUMS](SHA256SUMS) lists
the checksums of the distributed archives and companion files.

## Scope and reuse

The collection covers the finite-voxel kernels. The upstream 0.1-mm volumes
are referenced by checksum only. There are no patient images, clinical dose
maps or patient-specific calculations in this release. The kernels are
research data and have not been validated for individual treatment decisions.

- **Data and documentation** are licensed under [CC BY-NC 4.0](LICENSE-DATA.md).
  Credit the creators, link the license and describe changes. Commercial use is excluded.
- **Python reader** is licensed under [MIT](LICENSE-CODE).

Suggested citation

> DA-VSV kernel library contributors (2026). *DA-VSV Y-90 voxel S-value
> kernels*, version 1.0.0. GitHub.
> [Release v1.0.0](https://github.com/weberhuang312-alt/Y-90-dose-kernel/releases/tag/v1.0.0).
