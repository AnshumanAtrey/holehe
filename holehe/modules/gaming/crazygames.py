from holehe.web import site


@site("crazygames.com", "register")
async def crazygames(email, web):
    url = "https://identitytoolkit.googleapis.com/v1/accounts:createAuthUri"
    params = {"key": "AIzaSyAkBGn9sKEUBSMQ9CTFyHHxXas0tdcpts8"}
    payload = {"identifier": email, "continueUri": "https://www.crazygames.com/"}
    headers = {
        "Content-Type": "application/json",
        "origin": "https://www.crazygames.com",
        "referer": "https://www.crazygames.com/",
    }
    response = await web.post(url, params=params, json=payload, headers=headers)
    data = response.json()
    is_registered = data.get("registered")
    if is_registered is True:
        return True
    elif is_registered is False:
        return False
