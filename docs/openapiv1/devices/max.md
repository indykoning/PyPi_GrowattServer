# OpenAPI V1 - Max Device (device type 4)

The Max device offers the following methods

| Method | Arguments | Description |
|:---|:---|:---|
| `device.energy()` | None | Get latest energy data for a MAX inverter. This endpoint is rate limited, so avoid polling it too frequently; faster calls can fail with error 10012 (`error_frequently_access`). |
