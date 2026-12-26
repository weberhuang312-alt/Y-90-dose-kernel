# DA-VSV | Native 0.1 mm Y-90 dose kernels

**269 materials · 0.1 mm isotropic voxels · GATE Monte Carlo · v2.0.0**

[**Find a material and download a ZIP**](DOWNLOADS.md) · [All release assets](https://github.com/weberhuang312-alt/Y-90-dose-kernel/releases/tag/v2.0.0) · [CSV index](native_index.csv) · [ZIP checksums](NATIVE_SHA256SUMS)

Each 3D array gives the voxel S values for a uniformly active **0.1 mm cube** at the origin of a homogeneous medium. The values are stored in **mGy/(MBq·s)**. The library spans material densities from 0.339178 to 2.95348 g/cm³ and supports research on density-adaptive voxel S values (DA-VSV) for ⁹⁰Y dosimetry.

![Central planes of the native lung, muscle and hydroxyapatite kernels on the same physical and dose scales](native_planes.png)

The figure shows the central slice of three kernels at the original sampling interval. All three panels use the same logarithmic color scale. Only the display is cropped. Each download contains the full volume.

## Download

Choose a material in the [download table](DOWNLOADS.md). A ZIP contains a paired MetaImage header and RAW array, their SHA-256 checksums and the data license. Unzip each material into its own folder and keep its two data files together. Open the `.mhd` file with a MetaImage reader or use the Python example below.

| Material IDs | Materials | Array size | Voxel center coordinates on each axis | Uncompressed RAW per material |
|---|---:|---:|---:|---:|
| 1–60 | 60 | 1001 × 1001 × 1001 | −50 to +50 mm | 4,012,012,004 bytes |
| 61–269 | 209 | 501 × 501 × 501 | −25 to +25 mm | 503,006,004 bytes |

The [release assets](https://github.com/weberhuang312-alt/Y-90-dose-kernel/releases/tag/v2.0.0) total **15.26 GiB** compressed. Allow at least **323 GiB** for all extracted arrays in addition to the ZIPs. GitHub’s **Code → Download ZIP** includes the index and reader. Download the native arrays separately from the release.

## Read one kernel

Download [muscle material 73](https://github.com/weberhuang312-alt/Y-90-dose-kernel/releases/download/v2.0.0/Y90-0p1mm-073-MuscleGeneral_73.zip), [native.py](native.py) and [native_index.csv](native_index.csv) into the same folder. Run the following with Python 3.9 or later and NumPy.

```sh
python native.py 73
```

The first run checks the archive, extracts it into a new subfolder and verifies both files against the index. Later runs verify and open the extracted files. The array is memory-mapped read-only so inspecting one plane does not require a full-volume copy.

```python
from native import load

s, spacing = load(73, "Y90-0p1mm-073-MuscleGeneral_73")
print(s.shape, spacing)                  # (501, 501, 501) (0.1, 0.1, 0.1)
print(float(s[250, 250, 250]))           # 1565.1898193359375 mGy/(MBq s)
central_plane = s[250, :, :]            # [y, x]
```

## Geometry and units

The RAW array stores little-endian 32-bit floating-point numbers with x varying fastest. MetaImage lists axes in x, y, z order. NumPy indexes the volume as `[z, y, x]`. The center index is 500 or 250 on each axis, using zero-based indexing. The origin is the center of the source voxel.

The stored value equals the accumulated simulated dose in Gy multiplied by 10⁹ and divided by the number of simulated decays. Multiply the stored value by 10⁻⁹ to obtain Gy per decay. For a single source voxel, multiplying by time-integrated activity in MBq·s gives the absorbed dose in mGy. Do not divide by the event count again or normalize the array to unit sum.

These are homogeneous responses. Heterogeneous calculations require a material assignment and a target mass model. Changing the header spacing alone does not account for a change in source and target voxel dimensions.

## Provenance

The simulations used GATE and the ⁹⁰Y beta spectrum from ICRP Publication 107. Each ZIP preserves the archived 0.1 mm S-value header and array byte for byte. The [index](native_index.csv) records material ID, simulation density, geometry, central S value, event count, file sizes, SHA-256 digests and direct download URL. IDs identify materials in this library and have no fixed correspondence to scanner HU.

- The first 60 simulations used 100,000,000 events each. The other 209 used 99,999,984 each. Use the event count in the index or header. The run label in a source filename is not an event count.
- GATE statistics files document 239 event counts. For IDs 1–11, 13–30 and 60, the executed scripts, output logs and scheduler records confirm completion of the events before a memory allocation failure during uncertainty processing. Only the dose component was retained for these 30 materials. The index reflects this later verification, while the original headers retain the conversion-time provenance labels.
- Release checks included file hashes, geometry, finite nonnegative values, the position of the maximum, integrated energy and readback of every compressed volume. These checks establish file integrity and consistency with the archived simulations. They do not establish clinical accuracy.

The release contains no patient images, activity maps, organ masks or uncertainty arrays. These simulated data are intended for research and have not been validated for individual treatment decisions.

## Earlier derived grids

[Version 1.0.0](https://github.com/weberhuang312-alt/Y-90-dose-kernel/tree/v1.0.0) documents the five derived grids. The `g*.zip` archives, `davsv.py`, `index.csv`, `materials.csv`, `kernels.png` and [FORMAT.md](FORMAT.md) in the repository belong to that edition. Use [native_index.csv](native_index.csv) and [native.py](native.py) for the 0.1 mm volumes. [SHA256SUMS](SHA256SUMS) covers repository files. [NATIVE_SHA256SUMS](NATIVE_SHA256SUMS) covers the 269 release ZIPs.

## License and citation

Data, figures and documentation are available under [CC BY-NC 4.0](LICENSE-DATA.md). Give credit, cite the source, link the license and indicate changes. Commercial use is excluded. The Python readers are licensed under [MIT](LICENSE-CODE).

> DA-VSV kernel library contributors (2026). *DA-VSV Y-90 native 0.1 mm S kernels*, version 2.0.0. [GitHub release](https://github.com/weberhuang312-alt/Y-90-dose-kernel/releases/tag/v2.0.0).
