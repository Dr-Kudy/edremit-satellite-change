"""Build seven analysis footprints for GIS review, then test the geographic round-trip."""
import csv
import json
from pathlib import Path
from osgeo import ogr, osr

ROOT = Path(__file__).resolve().parents[1]
osr.UseExceptions()
ogr.UseExceptions()


def crs(code):
    s = osr.SpatialReference()
    s.ImportFromEPSG(code)
    s.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    return s


def main():
    utm, wgs = crs(32635), crs(4326)
    to_geo = osr.CoordinateTransformation(utm, wgs)
    to_grid = osr.CoordinateTransformation(wgs, utm)
    features = []
    with (ROOT / "results/sites.csv").open() as stream:
        for r in csv.DictReader(stream):
            if r["selected"] != "True":
                continue
            e, n = int(r["east"]), int(r["north"])
            ring = [[x, y] for x, y, _ in to_geo.TransformPoints(
                [(e+i, n+j) for i, j in ((-30,-30),(30,-30),(30,30),(-30,30),(-30,-30))])]
            geometry = dict(type="Polygon", coordinates=[ring])
            test = ogr.CreateGeometryFromJson(json.dumps(geometry))
            test.Transform(to_grid)
            if abs(test.GetArea() - 3600) > .01 or test.Centroid().Distance(
                    ogr.CreateGeometryFromWkt(f"POINT ({e} {n})")) > .001:
                raise ValueError("Incorrect UTM footprint")
            attrs = dict(site=r["site"], east=e, north=n, priority=r["priority"]=="True",
                         d36_db=float(r["d36_db"]), a131_db=float(r["a131_db"]),
                         status="exploratory cell")
            features.append(dict(type="Feature", properties=attrs, geometry=geometry))
    output = ROOT / "build/sites.geojson"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(dict(type="FeatureCollection", features=features), indent=2)+"\n")
    print(f"{len(features)} valid analysis polygons, checked against EPSG:32635")


if __name__ == "__main__":
    main()
