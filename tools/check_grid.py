"""Compare analytical Landsat overlap weights to GDAL area averaging on real red bands."""
import numpy as np
from osgeo import gdal, osr
from derive import SCENES, landsat_grid, read


def main():
    ref = osr.SpatialReference()
    ref.ImportFromEPSG(32635)
    errors = []
    for scene in SCENES:
        if scene["collection"] != "landsat-c2-l2":
            continue
        band = read(scene, "red") * .0000275 - .2
        src = gdal.GetDriverByName("MEM").Create("", 665, 340, 1, gdal.GDT_Float64)
        src.SetGeoTransform((485295, 30, 0, 4387905, 0, -30))
        src.SetProjection(ref.ExportToWkt())
        src.GetRasterBand(1).WriteArray(band)
        dst = gdal.Warp("", src, format="MEM", width=329, height=166, resampleAlg="average",
                        outputBounds=(485400, 4377860, 505140, 4387820),
                        outputType=gdal.GDT_Float64, errorThreshold=0)
        if dst.GetGeoTransform() != (485400, 60, 0, 4387820, 0, -60):
            raise ValueError("GDAL footprint differs from target")
        expected = dst.ReadAsArray()
        actual = landsat_grid(band)
        np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-7)
        errors.append(np.max(np.abs(expected - actual)))
    if len(errors) != 8:
        raise ValueError("Expected eight optical dates")
    print(f"PASS: eight complete red-band grids. Maximum absolute discrepancy {max(errors):.3g}")


if __name__ == "__main__":
    main()
