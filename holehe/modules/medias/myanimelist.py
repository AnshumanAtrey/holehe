from holehe.web import NoAnswer, site


@site("myanimelist.net", "register")
async def myanimelist(email, web):
    url = "https://myanimelist.net/signup/email/validate"
    payload = {"email": email}
    headers = {
        "Accept": "application/json, text/plain, */*",
        "x-requested-with": "XMLHttpRequest",
        "origin": "https://myanimelist.net",
        "referer": "https://myanimelist.net/register.php?",
    }
    response = await web.post(url, data=payload, headers=headers)
    if response.status_code != 200:
        raise NoAnswer(f"HTTP Error: {response.status_code}")
    data = response.json()
    errors = data.get("errors", [])
    resp_data = data.get("data")
    if errors and any(("already have an account" in err.get("message", "") for err in errors)):
        return True
    elif isinstance(resp_data, list) and len(resp_data) == 0:
        return False
