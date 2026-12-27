from holehe.web import site


@site("xda-developers.com", "register")
async def xda(email, web):
    url = "https://www.xda-developers.com/check-user-exists/"
    params = {"email": email, "subscribe": "true"}
    headers = {"Accept": "application/json", "Referer": "https://www.xda-developers.com/"}
    response = await web.get(url, params=params, headers=headers)
    data = response.json()
    exists = data.get("userExists")
    if exists is True:
        return True
    if exists is False:
        return False
