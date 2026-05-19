# IVT Geo 600 – Home Assistant Integration

Custom component for IVT Geo 600 heat pumps with K30 module.  
Supports both **local HTTP** (older IP-modules) and **Bosch Cloud** (K30 RF WiFi).

## Installation via HACS

1. Open HACS → Integrations → ⋮ → Custom repositories
2. Add URL: `https://github.com/Tokmos/IVT_K30_HA`  Category: Integration
3. Search for **IVT Geo 600** and install
4. Restart Home Assistant
5. Settings → Integrations → Add → **IVT Geo 600**

## Setup

### Bosch Cloud (K30 RF) — recommended for K30 WiFi modules

Choose **Log in with Bosch SingleKey ID**:
1. Enter your Device ID (gateway serial, on the K30 sticker)
2. Open the shown auth URL in a browser
3. Log in with your Bosch SingleKey ID account
4. Copy the full redirect URL (`com.bosch.tt.dashtt.pointt://...`) and paste it back

Alternatively choose **Paste tokens manually** if you already have tokens from `bosch-thermostat-client-python`.

### Local HTTP — for older IVT IP-modules

Enter IP address, port (default 80), token (from sticker, dashes removed automatically) and password (set in the IVT Anywhere app).

## Sensors

### Cloud mode (K30 RF)
| Sensor | Source |
|--------|--------|
| Outdoor Temperature | System |
| Room Temperature | Heating circuit |
| Heating Target / Comfort / ECO levels | Heating circuit |
| Max Flow Temperature | Heating circuit |
| Supply / Return Temperature | Heat source |
| Hot Water Temperature + Target + ECO / ECO+ / Comfort | DHW circuit |
| Compressor Modulation (%) | Heat source |
| Heat Pump Starts | Heat source |

### Local mode
Sensors are auto-discovered on first connect. Up to 12 temperature endpoints probed.

## Token refresh

Cloud tokens are refreshed automatically and persisted back into the config entry — no manual renewal needed.

## Notes

- K30 RF module communicates via Bosch cloud only — local HTTP mode will not work with K30 RF
- Local HTTP uses AES-256-ECB encryption with key derived from token + MAGIC_IVT via MD5
- Polling interval: 60 seconds (configurable in `const.py`)
