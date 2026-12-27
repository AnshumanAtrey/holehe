import secrets
import time
import uuid

from holehe.web import site


def _generate_device_id() -> str:
    return f"{uuid.uuid4()}R"


def _generate_app_instance_id() -> str:
    return secrets.token_hex(16)


def _generate_timestamp() -> int:
    return int(time.time() * 1000)


@site("locketcamera.com", "register")
async def locket(email, web):
    url = "https://api.locketcamera.com/validateEmailAddress"
    payload = {
        "data": {
            "analytics": {
                "amplitude": {"device_id": _generate_device_id(), "session_id": _generate_timestamp()},
                "experiments": {
                    "android_flag_2": 800,
                    "android_flag_1": 0,
                    "android_flag_9": 0,
                    "android_flag_8": 807,
                    "android_flag_7": 200,
                    "android_flag_6": 200,
                    "android_flag_5": 403,
                    "android_flag_4": 0,
                    "android_flag_10": 0,
                    "android_flag_3": 0,
                },
                "google_analytics": {"app_instance_id": _generate_app_instance_id()},
                "android_version": "1.234.2",
                "android_build": "577",
                "platform": "android",
            },
            "operation": "sign_in",
            "email": email,
        }
    }
    headers = {"User-Agent": "okhttp/4.12.0", "Content-Type": "application/json; charset=utf-8"}
    response = await web.post(url, json=payload, headers=headers)
    if response.status_code == 200:
        data = response.json()
        result_obj = data.get("result", {})
        status_val = result_obj.get("status")
        needs_reg = result_obj.get("needs_registration")
        err_msg = str(result_obj.get("error", ""))
        if needs_reg is False and status_val == 200:
            return True
        elif status_val == 601 or "does not exist" in err_msg:
            return False
