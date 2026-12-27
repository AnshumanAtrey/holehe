from holehe.web import NoAnswer, site


@site("adobe.com", "login")
async def adobe(email, web):
    url = "https://auth.services.adobe.com/signin/v2/users/accounts"
    payload = {"username": email, "usernameType": "EMAIL"}
    headers = {
        "Accept": "application/json, text/plain, */*",
        "Content-Type": "application/json",
        "x-ims-clientid": "BehanceWebSusi1",
        "Origin": "https://auth.services.adobe.com",
        "Referer": "https://www.behance.net/",
    }
    response = await web.post(url, json=payload, headers=headers)
    response.raise_for_status()
    data = response.json()
    if not isinstance(data, list):
        raise NoAnswer("Unexpected response body")
    if not data:
        return False
    for account in data:
        methods = account.get("authenticationMethods", [])
        if any((m.get("id") == "password" for m in methods)):
            return True
    raise NoAnswer("an account without a password, often one its company manages")
