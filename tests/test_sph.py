"""Stop SOC returned by the SPH AC charge/discharge readers in the V1 API."""

import pytest

import growattServer
from growattServer.open_api_v1.devices import Sph

CHARGE = ("read_ac_charge_times", "charge_stop_soc", "wchargeSOCLowLimit", 100)
DISCHARGE = ("read_ac_discharge_times", "discharge_stop_soc", "wdisChargeSOCLowLimit", 10)

both_directions = pytest.mark.parametrize(
    ("method", "result_key", "field", "default"),
    [CHARGE, DISCHARGE],
    ids=["charge", "discharge"],
)


@pytest.fixture
def sph():
    return Sph(growattServer.OpenApiV1(token="test-token"), "ABC1234567")  # noqa: S106


@both_directions
def test_stop_soc_is_read_from_limit2(sph, method, result_key, field, default):
    settings = {f"{field}1": 80, f"{field}2": 62}

    assert getattr(sph, method)(settings)[result_key] == 62


@both_directions
def test_stop_soc_prefers_limit2_over_unsuffixed_field(sph, method, result_key, field, default):
    settings = {field: 55, f"{field}2": 62}

    assert getattr(sph, method)(settings)[result_key] == 62


@both_directions
def test_stop_soc_of_zero_is_kept(sph, method, result_key, field, default):
    settings = {field: 55, f"{field}2": 0}

    assert getattr(sph, method)(settings)[result_key] == 0


@both_directions
@pytest.mark.parametrize("empty", [None, "null", ""])
def test_stop_soc_falls_back_to_unsuffixed_field(sph, method, result_key, field, default, empty):
    assert getattr(sph, method)({field: 55})[result_key] == 55
    assert getattr(sph, method)({field: 55, f"{field}2": empty})[result_key] == 55


@both_directions
@pytest.mark.parametrize("empty", [None, "null", ""])
def test_stop_soc_defaults_when_no_value_is_set(sph, method, result_key, field, default, empty):
    assert getattr(sph, method)({field: empty, f"{field}2": empty})[result_key] == default


@both_directions
def test_stop_soc_ignores_limit1(sph, method, result_key, field, default):
    assert getattr(sph, method)({f"{field}1": 80})[result_key] == default
