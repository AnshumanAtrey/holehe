import re

from holehe.web import NoAnswer, site


@site("myspace.com", "register")
async def myspace(email, web):
    page = await web.get("https://myspace.com/signup/email")
    token = re.search(r'<input name="csrf" type="hidden" value="([^"]+)"', page.text)
    if not token:
        raise NoAnswer("no token on the signup page")
    response = await web.post(
        "https://myspace.com/ajax/account/validateemail",
        data={"email": email},
        headers={
            "Hash": token.group(1),
            "Origin": "https://myspace.com",
            "Referer": "https://myspace.com/signup/email",
            "X-Requested-With": "XMLHttpRequest",
        },
    )
    if "This email address was already used to create an account." in response.text:
        return True
    if response.json().get("validationResult") == "Success":
        return False
