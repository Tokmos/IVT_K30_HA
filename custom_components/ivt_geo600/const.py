DOMAIN = "ivt_geo600"
DEFAULT_PORT = 80
DEFAULT_SCAN_INTERVAL = 60  # seconds

# Local HTTP
MAGIC_IVT = bytes.fromhex(
    "867845e97c4e29dce522b9a7d3a3e07b152bffadddbed7f5ffd842e9895ad1e4"
)

TEMPERATURE_ENDPOINTS: dict[str, tuple[str, str]] = {
    "outdoor_t1": ("Outdoor Temperature", "/system/sensors/temperatures/outdoor_t1"),
    "supply_t1": ("Flow Temperature", "/system/sensors/temperatures/supply_t1"),
    "return_t1": ("Return Temperature", "/system/sensors/temperatures/return"),
    "hotwater": ("Hot Water Temperature", "/dhwCircuits/dhw1/actualTemp"),
    "room_t1": ("Room Temperature", "/system/sensors/temperatures/room_t1"),
    "solar_t1": ("Solar Temperature", "/system/sensors/temperatures/solar_t1"),
    "brine_in": ("Brine In Temperature", "/system/sensors/temperatures/brine_in"),
    "brine_out": ("Brine Out Temperature", "/system/sensors/temperatures/brine_out"),
    "discharge_t1": (
        "Compressor Discharge Temperature",
        "/system/sensors/temperatures/discharge_t1",
    ),
    "pool_t1": ("Pool Temperature", "/system/sensors/temperatures/pool_t1"),
    "switch_t1": ("Switch Temperature", "/system/sensors/temperatures/switch_t1"),
    "collector_t1": (
        "Collector Temperature",
        "/system/sensors/temperatures/collector_t1",
    ),
}

# Bosch Cloud (PoinTT / SingleKey ID)
POINTT_BASE_URL = (
    "https://pointt-api.bosch-thermotechnology.com/pointt-api/api/v1/gateways/"
)
SINGLEKEY_AUTH_URL = "https://singlekey-id.com/auth/en-us/login"
SINGLEKEY_TOKEN_URL = "https://singlekey-id.com/auth/connect/token"

CLOUD_CLIENT_ID = "762162C0-FA2D-4540-AE66-6489F189FADC"
CLOUD_REDIRECT_URI = "com.bosch.tt.dashtt.pointt://app/login"
CLOUD_CODE_VERIFIER = "abcdefghijklmnopqrstuvwxyz0123456789abcdefghijklm"
CLOUD_SCOPES = " ".join(
    [
        "openid",
        "email",
        "profile",
        "offline_access",
        "pointt.gateway.claiming",
        "pointt.gateway.removal",
        "pointt.gateway.list",
        "pointt.gateway.users",
        "pointt.gateway.resource.dashapp",
        "pointt.castt.flow.token-exchange",
        "bacon",
    ]
)

CONF_CONNECTION_TYPE = "connection_type"
CONF_DEVICE_ID = "device_id"
CONF_ACCESS_TOKEN = "access_token"
CONF_REFRESH_TOKEN = "refresh_token"
CONF_TOKEN_EXPIRES_AT = "token_expires_at"

CONN_LOCAL = "local"
CONN_CLOUD = "cloud"

CLOUD_TEMP_SENSORS: dict[str, tuple[str, str]] = {
    "outdoor_t1": ("Outdoor Temperature", "/system/sensors/temperatures/outdoor_t1"),
    "room_t1": ("Room Temperature", "/heatingCircuits/hc1/roomtemperature"),
    "hc_setpoint": ("Heating Target", "/heatingCircuits/hc1/currentRoomSetpoint"),
    "hc_comfort": (
        "Heating Comfort Level",
        "/heatingCircuits/hc1/temperatureLevels/comfort2",
    ),
    "hc_eco": ("Heating ECO Level", "/heatingCircuits/hc1/temperatureLevels/eco"),
    "hc_max_flow": (
        "Max Flow Temperature",
        "/heatingCircuits/hc1/temperatureLevels/hdTop",
    ),
    "hs_supply": ("Supply Temperature", "/heatSources/hs1/supplyTemperature"),
    "hs_return": ("Return Temperature", "/heatSources/hs1/returnTemperature"),
    "dhw_actual": ("Hot Water Temperature", "/dhwCircuits/dhw1/actualTemp"),
    "dhw_setpoint": ("Hot Water Target", "/dhwCircuits/dhw1/currentSetpoint"),
    "dhw_eco": ("DHW ECO Level", "/dhwCircuits/dhw1/temperatureLevels/low"),
    "dhw_ecoplus": ("DHW ECO+ Level", "/dhwCircuits/dhw1/temperatureLevels/low2"),
    "dhw_comfort": ("DHW Comfort Level", "/dhwCircuits/dhw1/temperatureLevels/high"),
}

CLOUD_NUMERIC_SENSORS: dict[str, tuple[str, str, str | None]] = {
    "hs_modulation": (
        "Compressor Modulation",
        "/heatSources/hs1/actualModulation",
        "%",
    ),
    "hs_num_starts": (
        "Heat Pump Starts",
        "/heatSources/hs1/numberOfStarts",
        None,
    ),
}
