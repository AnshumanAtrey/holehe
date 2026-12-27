import secrets
import time

from holehe.web import NoAnswer, site


def _generate_device_id() -> str:
    return secrets.token_hex(8)


def _generate_timestamp() -> str:
    return str(int(time.time() * 1000))


@site("rappi.com", "login")
async def rappi(email, web):
    url_check = "https://services.rappi.com.ar/api/rocket/user/account/check-email"
    device_id = _generate_device_id()
    ts = _generate_timestamp()
    headers = {
        "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 13; Pixel 6 Build/TP1A.220624.021)",
        "Accept": "application/json",
        "user_id": "",
        "custom_country_code": "AR",
        "deviceid": device_id,
        "app-version": "88721",
        "app-version-name": "8.35.20260724-88721",
        "store-platform": "google",
        "amplitude-session-id": ts,
        "timestamp": ts,
        "request_timestamp": ts,
        "language": "en",
        "country-code": "AR",
        "fp_dp_id": "3703578013",
        "content-type": "application/json; charset=UTF-8",
    }
    payload_check = {"email": email}
    response = await web.post(url_check, json=payload_check, headers=headers)
    if response.status_code == 200:
        data = response.json()
        if data.get("exists") is False:
            return False
    else:
        raise NoAnswer(f"Unexpected response status: {response.status_code}")
    return data.get("exists")
