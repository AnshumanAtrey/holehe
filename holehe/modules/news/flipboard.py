from holehe.web import site


@site("flipboard.com", "register")
async def flipboard(email, web):
    url = "https://fbprod.flipboard.com/v1/flipboard/checkEmail/0"
    params = {
        "email": email,
        "ver": "4.3.56.5508",
        "device": "aphone-google-pixel-30",
        "locale": "en_US",
        "lang": "en",
        "locale_cg": "en_US",
        "screensize": "6.0",
        "app": "flipboard",
        "udid": "8610cbecde6c89b6b0cb5449f2cd9f13d1cba8f4",
        "tuuid": "52987290-d242-48a8-b10c-7b87fd8c7424",
    }
    headers = {}
    response = await web.get(url, params=params, headers=headers)
    data = response.json()
    success = data.get("success")
    valid = data.get("valid")
    errorcode = data.get("errorcode")
    code = data.get("code")
    if success is True:
        if errorcode == 3109:
            return True
        if errorcode == 3108:
            return False
        if valid is True and errorcode is None and (code == 200):
            return False
