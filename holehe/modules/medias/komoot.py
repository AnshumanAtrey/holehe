from holehe.web import site


@site("komoot.com", "login")
async def komoot(email, web):
    url = "https://www.komoot.com/v1/signin"
    payload = {"email": email, "reason": "header", "new_tab": False}
    headers = {
        "Accept": "application/json, text/plain, */*",
        "Content-Type": "application/json",
        "origin": "https://www.komoot.com",
        "referer": "https://www.komoot.com/signin?referrer=www.google.com&reason=header",
    }
    response = await web.post(url, json=payload, headers=headers)
    status = response.status_code
    if status == 200:
        data = response.json()
        response_type = data.get("type")
        if response_type == "login":
            return True
        if response_type == "register":
            return False
