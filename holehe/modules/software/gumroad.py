import re

from holehe.web import NoAnswer, site

SIGNUP_URL = "https://gumroad.com/signup"
CSRF_RE = re.compile('<meta name="csrf-token" content="([^"]+)"')


@site("gumroad.com", "register")
async def gumroad(email, web):
    page = await web.get(SIGNUP_URL)
    if page.status_code != 200:
        raise NoAnswer(f"Unexpected Gumroad signup response: {page.status_code}")
    token = CSRF_RE.search(page.text)
    if not token or "Signup/New" not in page.text:
        raise NoAnswer("Could not read Gumroad signup form")
    response = await web.post(
        SIGNUP_URL,
        json={"user": {"email": email, "password": "Q7~"}},
        headers={
            "origin": "https://gumroad.com",
            "referer": SIGNUP_URL,
            "x-csrf-token": token.group(1),
            "x-inertia": "true",
            "x-requested-with": "XMLHttpRequest",
        },
    )
    if response.status_code != 200:
        raise NoAnswer(f"Unexpected Gumroad signup response: {response.status_code}")
    data = response.json()
    if data.get("component") != "Signup/New":
        raise NoAnswer("Unexpected Gumroad signup page")
    flash = data.get("props", {}).get("flash") or {}
    message = flash.get("message")
    if message == "An account already exists with this email.":
        return True
    if message == "Password is too short (minimum is 4 characters)":
        return False
