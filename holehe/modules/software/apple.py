from holehe.web import NoAnswer, site


@site("apple.com", "login")
async def apple(email, web):
    """Apple names other ways to sign in for the accounts that have them. The reply for every other account is the one
    an unknown address gets."""
    response = await web.post(
        "https://idmsa.apple.com/appleauth/auth/federate",
        params={"isRememberMeEnabled": "false"},
        json={"accountName": email, "rememberMe": False},
        headers={
            "Accept": "application/json, text/javascript, */*; q=0.01",
            "X-Apple-Domain-Id": "2",
            "X-Apple-Locale": "en_us",
            "X-Apple-Auth-Context": "tv",
            "X-Requested-With": "XMLHttpRequest",
            "Origin": "https://idmsa.apple.com",
            "Referer": "https://idmsa.apple.com/",
        },
    )
    if response.json().get("primaryAuthOptions"):
        return True
    raise NoAnswer("Apple only shows some accounts, which does not rule one out")
