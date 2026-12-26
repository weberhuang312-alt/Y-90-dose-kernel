# Derived voxel grids (v1.0.0)

For the native 0.1 mm release, see the [main README](README.md) and [material downloads](DOWNLOADS.md).

Each ZIP covers one voxel grid. It contains the original compressed MetaImage
files in `kernels/`, a grid-specific index, a materials table and the data license.
Extract different grids to separate directories. Any MetaImage reader that supports
compressed, local payloads can open the individual `.mha` files.

## Geometry

A kernel gives the mean absorbed dose to each receiving voxel for a uniform
distribution of decays in the **central source voxel** in a homogeneous medium.
Source and target voxels have the same dimensions within a grid. Index offsets
represent physical displacement from the source. All dimensions are odd and the
central voxel has coordinates (0, 0, 0) mm. The image direction is the identity.

The grid ID stores x, y and z spacing in hundredths of a millimeter.
For example, `g221x221x442` represents 2.21 × 2.21 × 4.42 mm.
MetaImage reports sizes and spacings in x, y, z order. The Python reader returns
an array indexed as `[z, y, x]`. This distinction matters on noncubic grids.

## Scale

The stored unit is **mGy/(MBq·s)**. The file values already account for the
number of simulated decays. Multiply by 10⁻⁹ for Gy per decay. Do not normalize
the kernel to unit sum or divide by the history count again.

For a homogeneous material, convolving the kernel with time-integrated
activity in MBq·s per voxel gives mGy. For example, a source confined to
the central voxel with 1 MBq·s gives 0.6912801 mGy in that voxel for
material 73 on the 4.42-mm cubic grid.

The files contain homogeneous responses. A calculation for heterogeneous
media still requires a source assignment rule and a target mass model.
Changing the spacing in the image header does not compute a kernel for
a different voxel size.

## Catalogs

| Field | Meaning |
|---|---|
| `grid`, `material_id` | Together identify one stored kernel. Air (ID 0) has no kernel. |
| `material`, `density_g_cm3` | Simulation label and mass density in g/cm³. IDs are project identifiers, independent of scanner HU. |
| `spacing_x_mm`, `spacing_y_mm`, `spacing_z_mm` | Widths of the source and receiving voxels in millimeters. |
| `size_x`, `size_y`, `size_z` | Number of samples along each image axis. |
| `units`, `center_value` | Stored unit and dose coefficient at zero displacement. |
| `retained_integral_fraction` | Spatial integral retained relative to the native grid, as recorded at conversion and quality control. |
| `member`, `sha256` | Relative filename inside the ZIP and SHA-256 of the complete MHA file. |
| `events`, `event_evidence` | Histories and the source of the event count in the native simulation. |
| `native_edge_voxels`, `native_float32_sha256` | Edge length in 0.1-mm samples and archived hash of the corresponding native S-value RAW payload. |

The native hashes identify the upstream input shared by different voxel grids.
Use the MHA hashes in `index.csv` to verify the distributed files.

## Simulation and checks

The simulations used GATE and the ⁹⁰Y beta spectrum from ICRP Publication 107.
The native response was sampled on a 0.1-mm cubic grid with a uniform
0.1-mm cubic source. Conversion used fractional overlaps along each axis
to average over finite source and target volumes. The cropped supports
retained at least 99.99% of the native spatial integral, without rescaling.
This threshold measures truncation only. It does not bound voxelwise dose error.

The same 269 source simulations underlie all five grids. The simulation
statistics files establish event counts for 239 materials. For 30 materials
(IDs 1–11, 13–30 and 60), execution records confirm event completion before
a memory allocation failure during uncertainty processing. Only the dose
component was retained for these materials. No uncertainty arrays are distributed.

This collection contains simulated kernels. It excludes patient images, activity
maps, organ masks, scanner calibration curves, third-party spectral tables and
the upstream 0.1-mm volumes. The material densities are simulation settings.
The data have not been validated for individual treatment decisions.
