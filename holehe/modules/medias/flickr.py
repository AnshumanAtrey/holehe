from holehe.web import site


@site("flickr.com", "login")
async def flickr(email, web):
    response = await web.get(
        "https://identity-api.flickr.com/migration",
        params={"email": email},
        headers={"Origin": "https://identity.flickr.com", "Referer": "https://identity.flickr.com/login"},
    )
    data = response.json()
    if data.get("stat") == "ok":
        return True
    if data.get("code") in (1, 11):  # "User not found", and the login service not knowing the address
        return False
