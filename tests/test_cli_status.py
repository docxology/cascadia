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
