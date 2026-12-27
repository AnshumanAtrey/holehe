import re

from holehe.web import NoAnswer, site

SITE = "https://www.tumblr.com"


@site("tumblr.com", "register", browser="safari")
async def tumblr(email, web):
    """Tumblr looks at the address before the password, which is too short on purpose.

    It refuses Chrome, and only Chrome, from a server's address.
    """
    page = await web.get(f"{SITE}/")
    token = re.search(r'"API_TOKEN":"([^"]+)"', page.text)
    if not token:
        raise NoAnswer("no token on the home page")
    headers = {
        "Accept": "application/json",
        "Authorization": f"Bearer {token.group(1)}",
        "Origin": SITE,
        "Referer": f"{SITE}/register",
    }
    radar = await web.get(f"{SITE}/api/v2/radar", headers=headers)
    response = await web.post(
        f"{SITE}/api/v2/register/account/validate",
        json={"email": email, "password": "1", "tumblelog": "osintuserprobe"},
        headers={**headers, "X-CSRF": radar.headers.get("X-Csrf") or ""},
    )
    reply = response.json()["response"]
    return {2: True, 1030: False}.get(reply["code"])
