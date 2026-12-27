from holehe.web import Used, site


@site("id.atlassian.com", "login")
async def atlassian(email, web):
    response = await web.post(
        "https://id.atlassian.com/rest/check-username",
        json={"username": email},
        headers={"Accept": "application/json", "Referer": "https://id.atlassian.com/login"},
    )
    data = response.json()
    action = data.get("action")
    if action == "signup":
        return False
    if action in ("no_action", "social_login"):
        return Used(sign_in=", ".join(way for way, on in (data.get("identities") or {}).items() if on))
    if action == "redirect":
        return Used(sign_in="company login")
