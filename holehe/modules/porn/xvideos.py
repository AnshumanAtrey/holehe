from holehe.web import NoAnswer, site


@site("xvideos.com", "register")
async def xvideos(email, web):
    url = "https://www.xvideos.com/account/checkemail"
    params = {"email": email}
    headers = {
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "X-Requested-With": "XMLHttpRequest",
        "Referer": "https://www.xvideos.com/",
    }
    response = await web.get(url, params=params, headers=headers)
    if response.status_code != 200:
        raise NoAnswer(f"HTTP Error: {response.status_code}")
    data = response.json()
    exists_bool = data.get("result")
    message = data.get("message", "")
    if exists_bool is True:
        return False
    elif exists_bool is False:
        if message == "This email is already in use or its owner has excluded it from our website.":
            return True
