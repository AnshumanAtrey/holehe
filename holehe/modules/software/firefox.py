from holehe.web import site


@site("firefox.com", "register")
async def firefox(email, web):
    response = await web.post("https://api.accounts.firefox.com/v1/account/status", json={"email": email})
    return response.json().get("exists")
