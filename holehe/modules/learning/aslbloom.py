from holehe.web import site


@site("aslbloom.com", "register")
async def aslbloom(email, web):
    url = "https://app.aslbloom.com/api/searchForUser"
    headers = {
        "User-Agent": "okhttp/4.12.0",
        "Accept": "application/json, text/plain, */*",
        "Content-Type": "application/json",
    }
    payload = {"email": email}
    response = await web.post(url, json=payload, headers=headers)
    if response.status_code == 200:
        data = response.json()
        found_user = data.get("foundUser")
        if found_user == "YES":
            return True
        if found_user == "NO":
            return False
