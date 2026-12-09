"""Tests for MAX device support in the OpenAPI V1 client."""

from __future__ import annotations

import unittest

from growattServer.open_api_v1 import DeviceType, GrowattV1ApiError, OpenApiV1
from growattServer.open_api_v1.devices.max import Max


class FakeResponse:
    """Minimal response object returned by FakeSession."""

    def __init__(self, payload):
        self.payload = payload

    def json(self):
        return self.payload


class FakeSession:
    """Record requests instead of performing HTTP calls."""

    def __init__(self, payload):
        self.payload = payload
        self.headers = {}
        self.post_calls = []

    def post(self, url, data=None, **kwargs):
        self.post_calls.append((url, data, kwargs))
        return FakeResponse(self.payload)


class TestMax(unittest.TestCase):
    """Tests for MAX (device type 4) support."""

    def make_api(self, payload):
        api = OpenApiV1(token="test-token")
        api.session = FakeSession(payload)
        return api

    def test_get_device_returns_max_for_type_4(self):
        api = self.make_api({"error_code": 0, "data": {}})

        device = api.get_device(4, "ABC1234567")

        self.assertIsInstance(device, Max)
        self.assertEqual(device.device_type, 4)
        self.assertEqual(DeviceType.MAX, Max.DEVICE_TYPE_ID)

    def test_max_energy_posts_max_sn_to_endpoint(self):
        api = self.make_api(
            {"error_code": 0, "data": {"deviceSn": "ABC1234567"}}
        )

        result = api.max_energy("ABC1234567")

        self.assertEqual(result, {"deviceSn": "ABC1234567"})
        self.assertEqual(len(api.session.post_calls), 1)
        url, data, _kwargs = api.session.post_calls[0]
        self.assertTrue(url.endswith("v1/device/max/max_last_data"))
        self.assertEqual(data, {"max_sn": "ABC1234567"})

    def test_max_energy_raises_on_api_error(self):
        api = self.make_api(
            {"error_code": 10001, "error_msg": "no permission"}
        )

        with self.assertRaises(GrowattV1ApiError):
            api.max_energy("ABC1234567")


if __name__ == "__main__":
    unittest.main()
