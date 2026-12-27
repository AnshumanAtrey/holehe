import re

from holehe.web import NoAnswer, site


@site("codecademy.com", "register")
async def codecademy(email, web):
    headers = {
        "Accept": "application/json",
        "Referer": "https://www.codecademy.com/register?redirect=%2F",
        "Content-Type": "application/json",
        "Origin": "https://www.codecademy.com",
    }
    init_res = await web.get("https://www.codecademy.com/register", headers=headers)
    csrf_match = re.search('name="csrf-token" content="([^"]+)"', init_res.text)
    if not csrf_match:
        raise NoAnswer("Could not find CSRF token")
    headers["X-CSRF-Token"] = csrf_match.group(1)
    payload = {"user": {"email": email}}
    response = await web.post("https://www.codecademy.com/register/validate", headers=headers, json=payload)
    if response.status_code == 400 and "has already been taken" in response.text:
        return True
    elif response.status_code == 200:
        return False
