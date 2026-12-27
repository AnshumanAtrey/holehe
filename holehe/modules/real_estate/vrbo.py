from holehe.web import site


@site("vrbo.com", "register")
async def vrbo(email, web):
    response = await web.post(
        "https://www.vrbo.com/auth/aam/v3/status",
        json={"emailAddress": email},
        headers={"Origin": "https://www.vrbo.com", "x-homeaway-site": "vrbo"},
    )
    kinds = response.json().get("authType") or [None]
    return {"LOGIN_UMS": True, "SIGNUP": False}.get(kinds[0])
