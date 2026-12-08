"""Requests time out by default, so a stalled server cannot block forever."""
from unittest.mock import MagicMock

import pytest
import requests

from growattServer import GrowattApi, OpenApiV1
from growattServer.base_api import DEFAULT_TIMEOUT


def _mount_stalled_adapter(session: requests.Session) -> MagicMock:
    """Make every request on the session time out, recording what was sent."""
    adapter = MagicMock()
    adapter.send.side_effect = requests.exceptions.ReadTimeout("stalled")
    session.mount("https://", adapter)
    return adapter


def test_v1_write_uses_the_default_timeout():
    """The tlxSet write that hung Home Assistant now gives up."""
    api = OpenApiV1(token="token")
    adapter = _mount_stalled_adapter(api.session)

    with pytest.raises(requests.exceptions.ReadTimeout):
        api.min_write_parameter("SN123", "discharge_power", "50")

    assert adapter.send.call_args.kwargs["timeout"] == DEFAULT_TIMEOUT


def test_classic_request_uses_the_default_timeout():
    api = GrowattApi()
    adapter = _mount_stalled_adapter(api.session)

    with pytest.raises(requests.exceptions.ReadTimeout):
        api.plant_list("1")

    assert adapter.send.call_args.kwargs["timeout"] == DEFAULT_TIMEOUT


@pytest.mark.parametrize("timeout", [5, (3.05, 27), None])
def test_custom_timeout(timeout):
    api = OpenApiV1(token="token", timeout=timeout)
    adapter = _mount_stalled_adapter(api.session)

    with pytest.raises(requests.exceptions.ReadTimeout):
        api.min_write_parameter("SN123", "discharge_power", "50")

    assert adapter.send.call_args.kwargs["timeout"] == timeout


def test_timeout_set_on_a_call_wins():
    api = GrowattApi()
    adapter = _mount_stalled_adapter(api.session)

    with pytest.raises(requests.exceptions.ReadTimeout):
        api.session.get(api.get_url("x"), timeout=5)

    assert adapter.send.call_args.kwargs["timeout"] == 5  # noqa: PLR2004


def test_injected_session_keeps_its_own_timeout_behaviour():
    """A supplied session is used as is; its timeouts are the caller's business."""
    shared = requests.Session()
    adapter = _mount_stalled_adapter(shared)
    api = GrowattApi(session=shared, timeout=5)

    with pytest.raises(requests.exceptions.ReadTimeout):
        api.plant_list("1")

    assert adapter.send.call_args.kwargs["timeout"] is None
