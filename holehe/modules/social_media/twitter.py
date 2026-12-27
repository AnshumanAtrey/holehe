from holehe.web import site


@site("x.com", "register")
async def twitter(email, web):
    response = await web.get("https://api.x.com/i/users/email_available.json", params={"email": email})
    return response.json().get("taken")
