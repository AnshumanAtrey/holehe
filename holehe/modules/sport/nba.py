from holehe.web import Used, site


@site("nba.com", "register")
async def nba(email, web):
    url = "https://identity.nba.com/api/v1/profile/registrationStatus"
    payload = {"email": email}
    headers = {
        "Content-Type": "application/json",
        "x-client-platform": "web",
        "origin": "https://www.nba.com",
        "referer": "https://www.nba.com/",
    }
    response = await web.post(url, json=payload, headers=headers)
    status = response.status_code
    if status == 200:
        data = response.json()
        full = data.get("data", {}).get("isFull")
        if data.get("status") == "success" and full in (True, False):
            return Used(profile=None if full else "unfinished")
    if status == 400:
        data = response.json()
        if "INVALID_PROFILE_STATUS" in data.get("errorCodes", []) or "Profile not found" in data.get("data", {}).get(
            "message", ""
        ):
            return False
