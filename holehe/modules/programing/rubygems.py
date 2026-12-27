import re

from holehe.web import NoAnswer, site


@site("rubygems.org", "register")
async def rubygems(email, web):
    url_signup = "https://rubygems.org/sign_up"
    url_users = "https://rubygems.org/users"
    headers = {"origin": "https://rubygems.org", "referer": url_signup}
    init_res = await web.get(url_signup, headers=headers)
    if init_res.status_code != 200:
        raise NoAnswer(f"Failed to grab verification context: {init_res.status_code}")
    token_match = re.search('name="authenticity_token" value="([^"]+)"', init_res.text)
    if not token_match:
        raise NoAnswer("Could not scrape Rails authenticity token")
    csrf_token = token_match.group(1)
    payload = {
        "authenticity_token": csrf_token,
        "user[full_name]": "",
        "user[email]": email,
        "user[handle]": "",
        "user[password]": "",
        "user[public_email]": "0",
        "commit": "Sign up",
    }
    response = await web.post(url_users, data=payload, headers=headers)
    response_text = response.text
    if "has already been taken" in response_text:
        return True
    if "prohibited this user from being saved" in response_text or "Password can't be blank" in response_text:
        return False
