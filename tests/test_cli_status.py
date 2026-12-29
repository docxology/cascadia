"""Shell status for requested processing sources."""

import json
from unittest.mock import patch

import pandas as pd
import pytest

import cascadia


@pytest.mark.parametrize(
    ("tables", "expected"),
    [
        ({"earthquakes": pd.DataFrame()}, 0),
        ({"earthquakes": None}, 1),
        ({"earthquakes": pd.DataFrame(), "world_cities": None}, 1),
    ],
)
def test_process_exit_status(tables, expected):
    arguments = ["cascadia.py", "process", "--sources", *tables]
    with patch("sys.argv", arguments), patch.object(
        cascadia, "process_data", return_value=tables
    ):
        if expected:
            with pytest.raises(SystemExit) as exc:
                cascadia.main()
            assert exc.value.code == expected
        else:
            assert cascadia.main() is None


def test_integrate_exit_status_on_failure():
    arguments = [
        "cascadia.py", "integrate", "--sources", "earthquakes",
        "--metrics", "broken=no_such_column + 1",
    ]
    with patch("sys.argv", arguments), patch.object(
        cascadia, "integrate_data", return_value=None
    ):
        with pytest.raises(SystemExit) as exc:
            cascadia.main()
        assert exc.value.code == 1


def test_integrate_exit_status_on_success():
    arguments = ["cascadia.py", "integrate", "--sources", "earthquakes"]
    with patch("sys.argv", arguments), patch.object(
        cascadia, "integrate_data", return_value=object()
    ):
        assert cascadia.main() is None


@pytest.mark.parametrize(
    ("results", "expected"),
    [
        ({"earthquakes": "data/raw/earthquakes.geojson"}, 0),
        ({"earthquakes": None}, 1),
        ({"earthquakes": "data/raw/earthquakes.geojson", "world_cities": None}, 1),
    ],
)
def test_acquire_exit_status(results, expected):
    arguments = ["cascadia.py", "acquire", "--sources", *results]
    with patch("sys.argv", arguments), patch.object(
        cascadia, "acquire_data", return_value=results
    ):
        if expected:
            with pytest.raises(SystemExit) as exc:
                cascadia.main()
            assert exc.value.code == expected
        else:
            assert cascadia.main() is None


def test_malformed_metrics_argument_exits_with_status_2(capsys):
    arguments = [
        "cascadia.py", "integrate", "--sources", "earthquakes",
        "--metrics", "broken_no_equals",
    ]
    with patch("sys.argv", arguments), patch.object(
        cascadia, "integrate_data"
    ) as mock_integrate:
        with pytest.raises(SystemExit) as exc:
            cascadia.main()

    assert exc.value.code == 2
    mock_integrate.assert_not_called()
    assert "broken_no_equals" in capsys.readouterr().err


def test_empty_metric_name_or_expression_exits_with_status_2():
    for metric in ("=no_name", "no_expression=", "   =   "):
        arguments = [
            "cascadia.py", "integrate", "--sources", "earthquakes",
            "--metrics", metric,
        ]
        with patch("sys.argv", arguments), patch.object(
            cascadia, "integrate_data"
        ) as mock_integrate:
            with pytest.raises(SystemExit) as exc:
                cascadia.main()

        assert exc.value.code == 2
        mock_integrate.assert_not_called()


def test_valid_metrics_are_passed_to_integration():
    arguments = [
        "cascadia.py", "integrate", "--sources", "earthquakes",
        "--metrics", "total = earthquakes_value * 2",
    ]
    with patch("sys.argv", arguments), patch.object(
        cascadia, "integrate_data", return_value=object()
    ) as mock_integrate:
        assert cascadia.main() is None

    mock_integrate.assert_called_once_with(
        ["earthquakes"], {"total": "earthquakes_value * 2"}
    )


@pytest.mark.parametrize("cached", [False, True])
def test_process_failed_replacement_exits_one_and_preserves_cache(tmp_path, monkeypatch, cached):
    config = cascadia.config
    monkeypatch.setattr(config, "raw_data_dir", tmp_path)
    monkeypatch.setattr(config, "cache_dir", tmp_path)
    monkeypatch.setattr(config, "processed_data_dir", tmp_path / "processed")
    config.get_raw_data_path("earthquakes").write_text(json.dumps({
        "type": "FeatureCollection",
        "features": [{
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [-122.33, 47.61]},
            "properties": {"mag": 3.5},
        }],
    }))
    cache = config.get_cache_path("earthquakes")
    previous = b'{"last_processed":"2024-01-01T00:00:00"}'
    if cached:
        cache.write_bytes(previous)
    # A directory in the table's place rejects replacement even as a privileged user.
    destination = config.get_processed_data_path("earthquakes")
    destination.mkdir(parents=True)
    monkeypatch.setattr(
        "sys.argv", ["cascadia.py", "process", "--sources", "earthquakes", "--force"]
    )

    with pytest.raises(SystemExit) as exc:
        cascadia.main()

    assert exc.value.code == 1
    assert list(destination.parent.iterdir()) == [destination]
    if cached:
        assert cache.read_bytes() == previous
    else:
        assert not cache.exists()

    # The same raw input succeeds once the destination is available.
    destination.rmdir()
    assert cascadia.main() is None
    assert pd.read_csv(destination)["value"].tolist() == [3.5]
    assert json.loads(cache.read_text())["data_source"] == "earthquakes"


def test_integrate_can_export_a_partial_dataset(tmp_path, monkeypatch):
    config = cascadia.config
    monkeypatch.setattr(config, "processed_data_dir", tmp_path)
    cell = "8928308280fffff"
    pd.DataFrame({"h3_index": [cell], "value": [3.5]}).to_csv(
        config.get_processed_data_path("earthquakes"), index=False
    )
    monkeypatch.setattr(
        "sys.argv", ["cascadia.py", "integrate", "--sources", "earthquakes", "world_cities"]
    )

    assert cascadia.main() is None

    dataset = json.loads((tmp_path / "integrated_dataset.geojson").read_text())
    assert len(dataset["features"]) == 1
    properties = dataset["features"][0]["properties"]
    assert properties["h3_index"] == cell
    assert properties["earthquakes_value"] == 3.5
    assert "world_cities_value" not in properties
