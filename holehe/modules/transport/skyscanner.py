from holehe.web import NoAnswer, site


@site("skyscanner.net", "register")
async def skyscanner(email, web):
    url = "https://mobile.ds.skyscanner.net/g/traveller-auth-service/accounts/v2/search"
    headers = {
        "User-Agent": "Skyscanner/7.198 (Android 11; Mobile)",
        "origin": "https://www.skyscanner.net",
        "x-skyscanner-client": "skyscanner_android_app",
        "x-skyscanner-client-version": "7.198",
        "x-skyscanner-client-type": "net.skyscanner.android.main",
        "x-skyscanner-authenticated": "false",
        "x-skyscanner-device-os-type": "Android",
        "x-skyscanner-device-os-version": "11",
        "x-skyscanner-device": "Android-phone",
        "x-skyscanner-device-class": "phone",
        "x-skyscanner-client-network-type": "WIFI",
        "x-skyscanner-currency": "USD",
        "x-skyscanner-locale": "en-US",
        "x-skyscanner-market": "US",
        "content-type": "application/json; charset=UTF-8",
    }
    payload = {"email": email}
    response = await web.post(url, json=payload, headers=headers)
    data = response.json()
    if response.status_code == 200:
        if "providers" in data and isinstance(data["providers"], list) and (len(data["providers"]) > 0):
            return True
        raise NoAnswer("200 OK returned but 'providers' array missing or empty")
    if response.status_code == 404:
        if data.get("code") == 404 or "Not Found" in data.get("message", ""):
            return False
