import re

from holehe.web import NoAnswer, site

CHECK = "https://www.smule.com/user/check_email"


@site("smule.com", "register")
async def smule(email, web):
    page = await web.get(CHECK)
    token = re.search(r'name="csrf-param" />\s*<meta content="([^"]+)"', page.text)
    if not token:
        raise NoAnswer("no token on the page")
    response = await web.post(
        CHECK, data={"email": email}, headers={"X-CSRF-Token": token.group(1), "Origin": "https://www.smule.com"}
    )
    return {"True": True, "False": False}.get(str(response.json().get("email")))
