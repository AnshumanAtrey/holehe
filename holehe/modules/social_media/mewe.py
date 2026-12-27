from holehe.web import NoAnswer, site


@site("mewe.com", "register")
async def mewe(email, web):
    url = "https://mewe.com/api/v2/auth/check/user/email"
    headers = {
        "Accept": "application/json, text/plain, */*",
        "Content-Type": "application/json; charset=UTF-8",
        "Origin": "https://mewe.com",
        "Referer": "https://mewe.com/register",
    }
    payload = {"email": email}
    response = await web.post(url, json=payload, headers=headers)
    if response.status_code != 200:
        raise NoAnswer(f"HTTP Error: {response.status_code}")
    data = response.json()
    if data.get("exists") is True:
        return True
    elif data.get("exists") is False:
        return False
