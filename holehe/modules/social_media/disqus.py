import re

from holehe.web import NoAnswer, site

SIGNUP_URL = "https://disqus.com/profile/signup/"
EMAIL_TAKEN_MARKER = "The e-mail address you specified is already in use"


@site("disqus.com", "register")
async def disqus(email, web):
    headers = {"origin": "https://disqus.com", "referer": SIGNUP_URL}
    page = await web.get(SIGNUP_URL, headers=headers)
    match = re.search("name=[\\'\"]csrfmiddlewaretoken[\\'\"]\\s+value=[\\'\"]([^\\'\"]+)[\\'\"]", page.text)
    token = match.group(1) if match else web.cookies.get("csrftoken")
    if not token:
        raise NoAnswer("Token extraction failed")
    payload = {
        "csrfmiddlewaretoken": token,
        "display_name": "osintuser",
        "email": email,
        "password": "",
        "tos": "on",
        "privacy-policy": "on",
        "age-declaration": "on",
        "data-sharing": "on",
    }
    response = await web.post(
        SIGNUP_URL, data=payload, headers={**headers, "content-type": "application/x-www-form-urlencoded"}
    )
    body = response.text
    if EMAIL_TAKEN_MARKER in body:
        return True
    elif "errorlist" in body:
        return False
