"""Shell status for requested processing sources."""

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
