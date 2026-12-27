from holehe.web import site


@site("superporn.com", "register")
async def superporn(email, web):
    url = "https://api.superporn.com/signup/check-email"
    payload = {"lang": "en_US", "email": email}
    headers = {
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "Origin": "https://www.superporn.com",
        "Referer": "https://www.superporn.com/signup",
    }
    response = await web.post(url, data=payload, headers=headers)
    data = response.json()
    is_error = data.get("error")
    if is_error is True:
        if "Email is in use" in data.get("message", ""):
            return True
    elif is_error is False:
        if data.get("result") == "ok":
            return False
