from holehe.web import NoAnswer, site


@site("myfitnesspal.com", "register")
async def myfitnesspal(email, web):
    url = "https://www.myfitnesspal.com/api/idm/user-exists"
    headers = {
        "Accept": "application/json, text/plain, */*",
        "Referer": "https://www.myfitnesspal.com/account/create",
    }
    params = {"email": email}
    response = await web.get(url, params=params, headers=headers)
    if response.status_code != 200:
        raise NoAnswer(f"HTTP Error: {response.status_code}")
    data = response.json()
    if data.get("emailExists") is True:
        return True
    elif data.get("emailExists") is False:
        return False
