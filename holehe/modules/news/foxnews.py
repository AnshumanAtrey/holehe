from holehe.web import site


@site("foxnews.com", "login")
async def foxnews(email, web):
    response = await web.post(
        "https://id.fox.com/status/v2/status",
        json={"email": email},
        headers={
            "Origin": "https://auth.fox.com",
            "Referer": "https://auth.fox.com/",
            "x-api-key": "049f8b7844b84b9cb5f830f28f08648c",  # public, Fox's own login page sends it
        },
    )
    return response.json().get("found")
