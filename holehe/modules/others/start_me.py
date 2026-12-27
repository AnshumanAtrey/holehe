from holehe.web import NoAnswer, Used, site


@site("start.me", "register")
async def start_me(email, web):
    url = "https://start.me/users/check_email"
    headers = {"Accept": "application/json", "Referer": "https://start.me/users/sign_up"}
    response = await web.get(url, params={"email": email}, headers=headers)
    if response.status_code != 200:
        raise NoAnswer(f"Unexpected response status: {response.status_code}")
    data = response.json()
    if not isinstance(data, dict):
        raise NoAnswer("Unexpected response body format")
    exists = data.get("exists")
    if exists is True:
        extra = {}
        if data.get("locked") is True:
            extra["account_locked"] = True
        return Used(**extra)
    if exists is False:
        return False
