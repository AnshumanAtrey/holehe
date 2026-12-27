from holehe.web import Used, site


@site("espn.com", "register")
async def espn(email, web):
    url = "https://registerdisney.go.com/jgc/v8/client/ESPN-ONESITE.WEB-PROD/guest-flow"
    params = {"langPref": "en", "feature": "no-password-reuse"}
    headers = {
        "Content-Type": "application/json",
        "origin": "https://cdn.registerdisney.go.com",
        "referer": "https://cdn.registerdisney.go.com/",
    }
    payload = {"email": email}
    response = await web.post(url, params=params, json=payload, headers=headers)
    if response.status_code == 200:
        data = response.json().get("data", {})
        flow = data.get("guestFlow")
        if flow == "LOGIN_FLOW":
            return True
        elif flow == "RECOVERY_FLOW":
            return Used(account="has to be recovered")
        elif flow == "REGISTRATION_FLOW":
            return False
