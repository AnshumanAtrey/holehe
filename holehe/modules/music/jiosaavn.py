from holehe.web import site


@site("jiosaavn.com", "register")
async def jiosaavn(email, web):
    url = "https://www.saavn.com/api.php"
    payload = {
        "cc": "",
        "dolby_support": "false",
        "r_device": "true",
        "r_device_flow": "ir:,su,idr,",
        "app_version": "10.7.1",
        "_marker": "0",
        "ctx": "android",
        "tz": "UTC",
        "api_version": "4",
        "manufacturer": "Google",
        "provider_state": "checking",
        "readable_version": "10.7.1",
        "build": "TP1A.220624.021",
        "v": "548",
        "_format": "json",
        "is_jio_user": "false",
        "model": "Pixel 6",
        "__call": "user.isRegisteredEmail",
        "network_subtype": "",
        "state": "logout",
        "network_type": "WIFI",
        "email": email,
    }
    headers = {"User-Agent": "Dalvik/2.1.0 (Linux; U; Android 13; Pixel 6 Build/TP1A.220624.021)"}
    response = await web.post(url, data=payload, headers=headers)
    if response.status_code == 200:
        data = response.json()
        status = data.get("status")
        if status is False:
            return False
        elif status is True:
            return True
