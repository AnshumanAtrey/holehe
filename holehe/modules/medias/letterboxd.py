from holehe.web import NoAnswer, site

SITE = "https://letterboxd.com"


@site("letterboxd.com", "register")
async def letterboxd(email, web):
    """An empty sign-up. Letterboxd lists what is wrong with each field, the address included."""
    await web.get(f"{SITE}/sign-in/")
    token = web.cookies.get("com.xk72.webparts.csrf")
    if not token:
        raise NoAnswer("no token on the sign-in page")
    response = await web.post(
        f"{SITE}/user/standalone/register.do",
        data={"__csrf": token, "emailAddress": email, "username": "", "password": "", "termsAndAge": "true"},
        headers={"Origin": SITE, "Referer": f"{SITE}/register/standalone/", "X-Requested-With": "XMLHttpRequest"},
    )
    messages = response.json()["messages"]
    if "That email address is already associated with an account." in messages:
        return True
    if "Please complete your password." in messages and not any("email" in message for message in messages):
        return False
