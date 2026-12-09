"""MAX inverter (device type 4) support in the V1 API."""

import pytest

import growattServer
from growattServer import GrowattV1ApiError
from growattServer.open_api_v1.devices import Max

SN = "ABC1234567"


class _Response:
    def __init__(self, payload):
        self._payload = payload

    def json(self):
        return self._payload


class _RecordingSession:
    """Stands in for requests.Session and records every call."""

    def __init__(self, payload=None):
        self.calls = []
        self.payload = payload if payload is not None else {"error_code": 0, "error_msg": "", "data": {"ok": True}}

    def get(self, url, **kwargs):
        self.calls.append(("GET", url, kwargs))
        return _Response(self.payload)

    def post(self, url, **kwargs):
        self.calls.append(("POST", url, kwargs))
        return _Response(self.payload)


@pytest.fixture
def api():
    api = growattServer.OpenApiV1(token="test-token")  # noqa: S106
    api.session = _RecordingSession()
    return api


def test_get_device_returns_max_for_type_4(api):
    device = api.get_device(SN, growattServer.DeviceType.MAX.value)

    assert isinstance(device, Max)
    assert device.device_sn == SN


def test_max_energy_posts_serial_as_max_sn(api):
    assert api.max_energy(SN) == {"ok": True}

    method, url, kwargs = api.session.calls[0]
    assert method == "POST"
    assert url.endswith("v1/device/max/max_last_data")
    assert kwargs["data"] == {"max_sn": SN}


def test_api_errors_are_raised(api):
    api.session.payload = {"error_code": 10012, "error_msg": "error_frequently_access"}

    with pytest.raises(GrowattV1ApiError) as err:
        api.max_energy(SN)

    assert err.value.error_code == 10012
