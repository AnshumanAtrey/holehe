from holehe.web import Blocked, site


@site("any.do", "register")
async def anydo(email, web):
    """Any.do never refuses a connection it is limiting, it says no to everybody. Honest replies have a second field."""
    response = await web.post(
        "https://sm-prod2.any.do/check_email",
        json={"email": email},
        headers={"Origin": "https://desktop.any.do", "Referer": "https://desktop.any.do/"},
    )
    data = response.json()
    if "use_captcha" not in data:
        raise Blocked("is limiting this connection, and then says no to everybody")
    return data.get("user_exists")
