from holehe.web import site


@site("replit.com", "register")
async def replit(email, web):
    response = await web.post(
        "https://replit.com/data/user/exists",
        json={"email": email},
        headers={"Origin": "https://replit.com", "X-Requested-With": "XMLHttpRequest"},
    )
    return response.json().get("exists")
