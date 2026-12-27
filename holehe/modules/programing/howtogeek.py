from holehe.web import NoAnswer, site


@site("howtogeek.com", "register")
async def howtogeek(email, web):
    url = "https://www.howtogeek.com/check-user-exists/"
    headers = {"Accept": "application/json, text/plain, */*", "Referer": "https://www.howtogeek.com/"}
    params = {"email": email}
    response = await web.get(url, params=params, headers=headers)
    if response.status_code != 200:
        raise NoAnswer(f"HTTP Error: {response.status_code}")
    data = response.json()
    if data.get("userExists") is True:
        return True
    elif data.get("userExists") is False:
        return False
