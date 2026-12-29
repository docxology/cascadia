"""H3 geospatial utilities for Cascadia data integration system."""

import h3
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point, Polygon, MultiPolygon
from typing import List, Dict, Any, Optional, Tuple
import numpy as np

from .config import config

class H3Processor:
    """H3 geospatial indexing processor with data integration capabilities."""

    def __init__(self, resolution: Optional[int] = None):
        self.resolution = resolution or config.h3_resolution

    def point_to_h3(self, lat: float, lng: float) -> str:
        """Convert latitude/longitude point to H3 index."""
        return h3.latlng_to_cell(lat, lng, self.resolution)

    def polygon_to_h3_cells(self, geometry) -> List[str]:
        """Convert polygon or multipolygon geometry to H3 cell indices."""
        if isinstance(geometry, Polygon):
            return self._shapely_polygon_to_h3_cells(geometry)
        if isinstance(geometry, MultiPolygon):
            cells = set()
            for part in geometry.geoms:
                cells.update(self._shapely_polygon_to_h3_cells(part))
            return sorted(cells)
        return []

    def _shapely_polygon_to_h3_cells(self, polygon: Polygon) -> List[str]:
        """Convert a single shapely polygon (including holes) to H3 cells."""
        # Convert (lng, lat) to [(lat, lng), ...] for H3
        outer = [(lat, lng) for lng, lat in polygon.exterior.coords]
        holes = [
            [(lat, lng) for lng, lat in ring.coords]
            for ring in polygon.interiors
        ]
        h3_poly = h3.LatLngPoly(outer, *holes)
        return list(h3.polygon_to_cells(h3_poly, self.resolution))

    def h3_to_geometry(self, h3_index: str) -> Polygon:
        """Convert H3 index to polygon geometry."""
        boundary = h3.cell_to_boundary(h3_index)
        # Convert to shapely polygon
        coords = [(lng, lat) for lat, lng in boundary]
        return Polygon(coords)

    def aggregate_to_h3(self, gdf: gpd.GeoDataFrame,
                        value_column: str,
                        aggregation_func: str = 'sum') -> pd.DataFrame:
        """Aggregate each observation once per covered cell, including mixed inputs."""
        if aggregation_func not in ('sum', 'mean', 'count'):
            raise ValueError(f"Unsupported aggregation function: {aggregation_func}")

        cells = []
        for geometry, value in zip(gdf.geometry, gdf[value_column]):
            if isinstance(geometry, Point):
                # As in point-only processing, omit points without a reading.
                cell = self.point_to_h3(geometry.y, geometry.x) if pd.notna(value) else None
                cells.append(cell)
            else:
                cells.append(self.polygon_to_h3_cells(geometry))

        # Explode polygon covers while keeping each point as a single row.
        # Empty covers have no cell key and are excluded by groupby.
        observations = pd.DataFrame({
            'h3_index': cells,
            'value': gdf[value_column].values,
        }).explode('h3_index')
        return observations.groupby('h3_index', as_index=False)['value'].agg(aggregation_func)

    def aggregate_points_to_h3(self, gdf: gpd.GeoDataFrame,
                              value_column: str,
                              aggregation_func: str = 'sum') -> pd.DataFrame:
        """Aggregate point data to H3 hexagons."""
        points = gdf[gdf.geometry.geom_type == 'Point']
        return self.aggregate_to_h3(points, value_column, aggregation_func)

    def aggregate_polygons_to_h3(self, gdf: gpd.GeoDataFrame,
                                value_column: str,
                                aggregation_func: str = 'sum') -> pd.DataFrame:
        """Aggregate polygon data to H3 hexagons."""
        polygons = gdf[gdf.geometry.geom_type.isin(['Polygon', 'MultiPolygon'])]
        return self.aggregate_to_h3(polygons, value_column, aggregation_func)

    def h3_dataframe_to_geodataframe(self, df: pd.DataFrame) -> gpd.GeoDataFrame:
        """Convert H3 dataframe to GeoDataFrame with geometries."""
        geometries = []

        for _, row in df.iterrows():
            h3_index = row['h3_index']
            geometry = self.h3_to_geometry(h3_index)
            geometries.append(geometry)

        gdf = gpd.GeoDataFrame(df, geometry=geometries)
        return gdf

    def get_h3_neighbors(self, h3_index: str, ring_size: int = 1) -> List[str]:
        """Get neighboring H3 cells within specified ring size."""
        return h3.grid_disk(h3_index, ring_size)

    def calculate_h3_distance(self, h3_index1: str, h3_index2: str) -> int:
        """Calculate grid distance between two H3 indices."""
        return h3.grid_distance(h3_index1, h3_index2)

    def get_h3_center(self, h3_index: str) -> Tuple[float, float]:
        """Get latitude and longitude of H3 cell center."""
        return h3.cell_to_latlng(h3_index)
