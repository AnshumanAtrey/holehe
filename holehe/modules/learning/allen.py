from holehe.web import Used, site


@site("allen.in", "register")
async def allen(email, web):
    url = f"https://api.allen-live.in/api/v1/user/identities/{email}"
    headers = {
        "Accept": "application/json",
        "x-client-type": "mweb",
        "Origin": "https://allen.in",
        "Referer": "https://allen.in/",
    }
    params = {"communicable": "true", "identity_type": "EMAIL"}
    response = await web.get(url, params=params, headers=headers)
    data = response.json()
    reason = data.get("reason", "")
    if data.get("status") == 200 and reason == "OK":
        identities = data.get("data", {}).get("identities", [])
        masked_phone = None
        for item in identities:
            if item.get("identity_type") == "PHONE":
                masked_phone = item.get("identity_value")
                break
        if masked_phone:
            return Used(phoneNumber=f"+91{masked_phone}")
        return True
    if "Invalid email" in reason:
        return False
