from holehe.web import site


@site("aljazeera.com", "register")
async def aljazeera(email, web):
    url = "https://identitytoolkit.googleapis.com/v1/accounts:createAuthUri"
    params = {"key": "AIzaSyDWz9TZvPscN7qFdG6z1bvLh98eXVBSUPM"}
    payload = {"identifier": email, "continueUri": "https://www.aljazeera.com/account/sign-up"}
    headers = {
        "Content-Type": "application/json",
        "Origin": "https://www.aljazeera.com",
        "Referer": "https://www.aljazeera.com/",
    }
    response = await web.post(url, params=params, json=payload, headers=headers)
    data = response.json()
    is_registered = data.get("registered")
    if is_registered is True:
        return True
    if is_registered is False:
        return False
