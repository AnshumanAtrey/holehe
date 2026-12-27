from holehe.web import NoAnswer, site


@site("coursera.org", "register")
async def coursera(email, web):
    url = "https://www.coursera.org/api/userAccounts.v1"
    params = {"action": "getLoginMethods", "email": email}
    headers = {
        "Accept": "application/json",
        "X-Requested-With": "XMLHttpRequest",
        "X-Coursera-Application": "front-page",
        "Origin": "https://www.coursera.org",
        "Referer": "https://www.coursera.org/?authMode=signup",
    }
    response = await web.post(url, params=params, json={}, headers=headers)
    data = response.json()
    if "loginMethods" not in data:
        raise NoAnswer("Missing 'loginMethods' in response")
    methods = data["loginMethods"]
    if not isinstance(methods, list):
        raise NoAnswer(f"Unexpected data type for loginMethods: {type(methods)}")
    if len(methods) > 0:
        return True
    else:
        return False
