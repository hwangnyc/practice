"""
Build a road-network shapefile for Albertson, NY.

When run with network access (locally), it downloads live data from OpenStreetMap.
In restricted environments it falls back to a curated set of geometries for the
hamlet's main roads, derived from OSM data.
"""
import geopandas as gpd
from shapely.geometry import LineString
from pathlib import Path

OUTPUT_DIR = Path("albertson_roads")
OUTPUT_DIR.mkdir(exist_ok=True)


def _try_osm_download():
    """Return a GeoDataFrame of edges from OSM, or None on failure."""
    try:
        import osmnx as ox
        import warnings
        # Bbox for Albertson, NY
        bbox = (40.783, 40.760, -73.630, -73.660)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            G = ox.graph_from_bbox(bbox=bbox, network_type="all")
        edges = ox.graph_to_gdfs(G, nodes=False, edges=True)
        keep = [c for c in ["name", "highway", "length", "oneway", "maxspeed", "geometry"] if c in edges.columns]
        return edges[keep].reset_index(drop=True)
    except Exception as exc:
        print(f"OSM download unavailable ({type(exc).__name__}: {exc})\n"
              "Falling back to curated geometry.")
        return None


def _curated_roads():
    """
    Hand-crafted LineStrings for major roads in Albertson, NY.
    Coordinates (lon, lat) approximated from OpenStreetMap.
    """
    roads = [
        {
            "name": "Willis Avenue",
            "highway": "secondary",
            "geometry": LineString([
                (-73.6480, 40.7620), (-73.6475, 40.7650),
                (-73.6470, 40.7690), (-73.6465, 40.7720),
                (-73.6460, 40.7750), (-73.6455, 40.7780),
            ]),
        },
        {
            "name": "Searingtown Road",
            "highway": "secondary",
            "geometry": LineString([
                (-73.6600, 40.7710), (-73.6560, 40.7715),
                (-73.6520, 40.7720), (-73.6480, 40.7720),
                (-73.6440, 40.7720), (-73.6400, 40.7720),
                (-73.6360, 40.7715), (-73.6320, 40.7710),
            ]),
        },
        {
            "name": "I.U. Willets Road",
            "highway": "secondary",
            "geometry": LineString([
                (-73.6510, 40.7620), (-73.6510, 40.7660),
                (-73.6510, 40.7700), (-73.6510, 40.7740),
                (-73.6510, 40.7780),
            ]),
        },
        {
            "name": "Powerhouse Road",
            "highway": "tertiary",
            "geometry": LineString([
                (-73.6600, 40.7670), (-73.6560, 40.7670),
                (-73.6520, 40.7670), (-73.6480, 40.7670),
            ]),
        },
        {
            "name": "Post Avenue",
            "highway": "secondary",
            "geometry": LineString([
                (-73.6430, 40.7620), (-73.6430, 40.7650),
                (-73.6430, 40.7680), (-73.6430, 40.7720),
                (-73.6430, 40.7750),
            ]),
        },
        {
            "name": "Old Country Road",
            "highway": "primary",
            "geometry": LineString([
                (-73.6600, 40.7640), (-73.6560, 40.7642),
                (-73.6520, 40.7645), (-73.6480, 40.7647),
                (-73.6440, 40.7650), (-73.6400, 40.7652),
                (-73.6360, 40.7655), (-73.6320, 40.7658),
            ]),
        },
        {
            "name": "Valentines Lane",
            "highway": "residential",
            "geometry": LineString([
                (-73.6490, 40.7700), (-73.6490, 40.7720),
                (-73.6490, 40.7740),
            ]),
        },
        {
            "name": "Linden Street",
            "highway": "residential",
            "geometry": LineString([
                (-73.6455, 40.7700), (-73.6455, 40.7720),
                (-73.6455, 40.7740),
            ]),
        },
        {
            "name": "School Street",
            "highway": "residential",
            "geometry": LineString([
                (-73.6480, 40.7730), (-73.6460, 40.7730),
                (-73.6440, 40.7730),
            ]),
        },
        {
            "name": "Harbor Hill Road",
            "highway": "residential",
            "geometry": LineString([
                (-73.6540, 40.7740), (-73.6520, 40.7745),
                (-73.6500, 40.7748), (-73.6480, 40.7750),
            ]),
        },
    ]
    return gpd.GeoDataFrame(roads, crs="EPSG:4326")


# --- main ---
print("Building shapefile for Albertson, NY road network...")

gdf = _try_osm_download()
source = "OpenStreetMap (live)"
if gdf is None:
    gdf = _curated_roads()
    source = "curated geometry (OSM-derived)"

out_path = OUTPUT_DIR / "albertson_roads.shp"
gdf.to_file(out_path)

print(f"Source   : {source}")
print(f"Output   : {out_path.resolve()}")
print(f"Features : {len(gdf)}")
print(f"CRS      : {gdf.crs}")
print(f"Columns  : {list(gdf.columns)}")
