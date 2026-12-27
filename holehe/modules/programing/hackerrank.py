from holehe.web import NoAnswer, site


@site("hackerrank.com", "register")
async def hackerrank(email, web):
    url = "https://www.hackerrank.com/auth/valid_email"
    show_url = "https://www.hackerrank.com"
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "origin": "https://www.hackerrank.com",
        "referer": show_url,
    }
    payload = {"email": email}
    response = await web.post(url, json=payload, headers=headers)
    if response.status_code != 200:
        raise NoAnswer(f"HTTP Error: {response.status_code}")
    data = response.json()
    if data.get("internal_status_code") == "already_registered":
        return True
    if data.get("status") is True:
        return False
