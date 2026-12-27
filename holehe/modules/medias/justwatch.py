from holehe.web import site


@site("justwatch.com", "register")
async def justwatch(email, web):
    url = "https://identitytoolkit.googleapis.com/v1/accounts:createAuthUri"
    params = {"key": "AIzaSyDv6JIzdDvbTBS-JWdR4Kl22UvgWGAyuo8"}
    headers = {
        "Content-Type": "application/json",
        "x-client-version": "Chrome/JsCore/10.14.1/FirebaseCore-web",
        "origin": "https://www.justwatch.com",
        "referer": "https://www.justwatch.com/",
    }
    payload = {"identifier": email, "continueUri": "https://www.justwatch.com/"}
    response = await web.post(url, params=params, json=payload, headers=headers)
    if response.status_code == 200:
        data = response.json()
        registered = data.get("registered")
        if registered is True:
            return True
        elif registered is False:
            return False
