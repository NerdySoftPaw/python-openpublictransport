"""OTP REST reports cancelled trips through realtimeState."""

from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from openpublictransport.providers.vbn import VBNOTPProvider

TZ = ZoneInfo("Europe/Berlin")


def _time(state=None):
    entry = {"serviceDay": 1_800_000_000, "scheduledDeparture": 3600, "realtimeDeparture": 3600, "realtime": True}
    if state:
        entry["realtimeState"] = state
    return entry


@pytest.mark.parametrize(
    ("state", "expected"),
    [("CANCELED", True), ("UPDATED", False), ("SCHEDULED", False), (None, False)],
)
async def test_realtime_state_reaches_departure(state, expected):
    provider = VBNOTPProvider(session=None, api_key="test")

    async def fake_get(url, params=None):
        if url.endswith("/stoptimes"):
            return [{"pattern": {"id": "1:4:0:01", "desc": "4"}, "times": [_time(state)]}]
        return []

    provider._get = fake_get
    data = await provider.fetch_departures("1:000009013773", "", "", 10)
    departure = provider.parse_departure(data["stopEvents"][0], TZ, datetime.now(TZ))

    assert departure.cancelled is expected
    assert departure.to_dict()["cancelled"] is expected
