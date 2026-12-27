from holehe.web import NoAnswer, site


@site("neocities.org", "register")
async def neocities(email, web):
    url = "https://neocities.org/create_validate"
    payload = {"field": "email", "value": email, "is_education": "false"}
    headers = {
        "Accept": "application/json, text/plain, */*",
        "x-requested-with": "XMLHttpRequest",
        "origin": "https://neocities.org",
        "referer": "https://neocities.org/",
    }
    response = await web.post(url, data=payload, headers=headers)
    if response.status_code != 200:
        raise NoAnswer(f"HTTP Error: {response.status_code}")
    data = response.json()
    if "error" in data:
        if "already exists" in data["error"]:
            return True
        raise NoAnswer(f"Neocities error: {data['error']}")
    if data.get("result") == "ok":
        return False
