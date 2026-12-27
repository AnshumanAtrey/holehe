from holehe.web import Used, site


@site("timesofindia.com", "register")
async def indiatimes(email, web):
    url = "https://jsso.indiatimes.com/sso/crossapp/identity/web/checkUserExists"
    payload = {"identifier": email}
    headers = {
        "Content-Type": "application/json",
        "sdkversion": "0.8.1",
        "channel": "toi",
        "platform": "WAP",
        "Origin": "https://timesofindia.indiatimes.com",
        "Referer": "https://timesofindia.indiatimes.com/",
    }
    response = await web.post(url, json=payload, headers=headers)
    response.raise_for_status()
    data = response.json()
    user_status = data.get("data", {}).get("status", "")
    if user_status == "VERIFIED_EMAIL":
        return True
    elif user_status == "UNREGISTERED_EMAIL":
        return False
    elif user_status == "UNVERIFIED_EMAIL":
        return Used(**{"email": "unverified"})
