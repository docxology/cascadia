"""Offline checks for the environmental processing example."""

import geopandas as gpd
import h3
import pandas as pd
import pytest
from shapely.geometry import Point

from docs.examples.custom_processing import CustomIntegrator, custom_workflow_example
from src.utils.config import config


@pytest.mark.parametrize(
    ("readings", "category"),
    [
        ({"environmental": 0}, "Low"),
        ({"air_quality": 80, "water_quality": 40, "soil_contamination": 60}, "High"),
    ],
)
def test_custom_workflow_classifies_raw_readings_without_other_layers(
    tmp_path, monkeypatch, capsys, readings, category
):
    monkeypatch.setattr(config, "raw_data_dir", tmp_path)
    monkeypatch.setattr(config, "processed_data_dir", tmp_path / "processed")
    for source, score in readings.items():
        data = gpd.GeoDataFrame(
            {"environmental_score": [score]},
            geometry=[Point(-122.33, 47.61)],
            crs="EPSG:4326",
        )
        data.to_file(config.get_raw_data_path(source), driver="GeoJSON")

    custom_workflow_example()

    output = capsys.readouterr().out
    assert "Risk categories:" in output
    assert f"'{category}': 1" in output


def test_weighted_risk_uses_only_cells_with_all_three_readings():
    shared, missing, blank = [
        h3.latlng_to_cell(lat, lng, 11)
        for lat, lng in [(47.61, -122.33), (45.52, -122.68), (44.05, -123.08)]
    ]
    cells = [shared, missing, blank]
    tables = {
        "air_quality": pd.DataFrame({"h3_index": cells, "value": [80, 30, 20]}),
        "water_quality": pd.DataFrame({"h3_index": cells, "value": [40, 20, 30]}),
        "soil_contamination": pd.DataFrame({"h3_index": [shared, blank], "value": [60, None]}),
    }

    risk = CustomIntegrator().create_environmental_risk_index(tables)

    assert risk is not None
    assert risk["h3_index"].tolist() == [shared]
    assert risk["air_quality_value"].tolist() == [80]
    assert risk["environmental_risk_index"].tolist() == [62]
    assert risk["risk_category"].tolist() == ["High"]
    assert risk.geometry.is_valid.all()
