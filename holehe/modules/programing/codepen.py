import re

from holehe.web import NoAnswer, site

SIGNUP_URL = "https://codepen.io/accounts/signup/user/free"


@site("codepen.io", "register")
async def codepen(email, web):
    page = await web.get(SIGNUP_URL)
    token = re.search('<meta name="csrf-token" content="([^"]+)"', page.text)
    if page.status_code != 200 or not token:
        raise NoAnswer(f"Could not read CodePen signup form ({page.status_code})")
    response = await web.post(
        "https://codepen.io/accounts/duplicate_check",
        headers={"x-csrf-token": token.group(1)},
        data={"attribute": "email", "value": email, "context": "user"},
    )
    if response.status_code != 200:
        raise NoAnswer(f"Unexpected CodePen response: {response.status_code}")
    data = response.json()
    if data.get("success") is not True:
        raise NoAnswer("Unexpected CodePen response")
    errors = data.get("payload", {}).get("errors", {}).get("email")
    if errors == ["That Email is already taken. Please choose another!"]:
        return True
    if errors == []:
        return False
