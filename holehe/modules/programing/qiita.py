import re

from holehe.web import NoAnswer, site


@site("qiita.com", "register")
async def qiita(email, web):
    """An empty sign-up. Qiita lists what is wrong with each field, the address included."""
    page = await web.get("https://qiita.com/signup", params={"callback_action": "login_or_signup", "realm": "qiita"})
    token = re.search(r'name="csrf-token" content="([^"]+)"', page.text)
    if not token:
        raise NoAnswer("no token on the signup page")
    response = await web.post(
        "https://qiita.com/registration",
        data={"authenticity_token": token.group(1), "user[url_name]": "", "user[email]": email, "user[password]": ""},
        headers={"Origin": "https://qiita.com", "Referer": "https://qiita.com/signup"},
    )
    errors = re.search(r'"errors":\{"email":\[([^\]]*)\]', response.text)
    if errors and "has already been taken" in errors.group(1):
        return True
    if errors and not errors.group(1):
        return False
