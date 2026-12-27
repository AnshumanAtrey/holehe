import re

from holehe.web import NoAnswer, site

SIGNUP = "https://teamtreehouse.com/subscribe/new?trial=yes"


@site("teamtreehouse.com", "register")
async def teamtreehouse(email, web):
    page = await web.get(SIGNUP)
    token = re.search(r'name="csrf-token" content="([^"]+)"', page.text)
    if not token:
        raise NoAnswer("no token on the signup page")
    response = await web.post(
        "https://teamtreehouse.com/account/email_address",
        data={"email": email},
        headers={"X-CSRF-Token": token.group(1), "X-Requested-With": "XMLHttpRequest", "Referer": SIGNUP},
    )
    if "that email address is taken." in response.text:
        return True
    if response.text == '{"success":true}':
        return False
