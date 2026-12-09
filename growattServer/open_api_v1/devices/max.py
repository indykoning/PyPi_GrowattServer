"""MAX device file."""

from __future__ import annotations

from typing import Any

from .abstract_device import AbstractDevice


class Max(AbstractDevice):
    """MAX device type."""

    DEVICE_TYPE_ID = 4

    def energy(self) -> dict[str, Any]:
        """
        Get latest energy data for a MAX inverter.

        Note:
            This endpoint is rate limited, so avoid polling it too
            frequently; faster calls can fail with error 10012
            (`error_frequently_access`). Values in the response may
            be returned as strings.

        Returns:
            dict: A dictionary containing the MAX inverter energy data.

        Raises:
            GrowattV1ApiError: If the API returns an error response.
            requests.exceptions.RequestException: If there is an issue with the HTTP request.

        """
        response = self.api.session.post(
            self.api.get_url("device/max/max_last_data"),
            data={"max_sn": self.device_sn},
        )
        return self.api.process_response(
            response.json(), "getting MAX inverter energy data"
        )
