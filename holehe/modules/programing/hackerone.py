import re

from holehe.web import NoAnswer, site


@site("hackerone.com", "login")
async def hackerone(email, web):
    signup_url = "https://hackerone.com/sign_up"
    api_url = "https://hackerone.com/users"
    headers_init = {"referer": "https://hackerone.com/users/sign_in"}
    r_page = await web.get(signup_url, headers=headers_init)
    csrf_match = re.search('name="csrf-token" content="([^"]+)"', r_page.text)
    if not csrf_match:
        raise NoAnswer("Failed to extract CSRF token")
    csrf_token = csrf_match.group(1)
    reg_headers = {
        "x-requested-with": "XMLHttpRequest",
        "accept": "application/json, text/javascript, */*; q=0.01",
        "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
        "x-csrf-token": csrf_token,
        "origin": "https://hackerone.com",
        "referer": "https://hackerone.com/users/sign_up",
    }
    payload = {
        "user[name]": "St33l_h3art_g3t_n0_l0v3",
        "user[username]": "kn0wl3dg3_is_curs3",
        "user[email]": email,
        "user[password]": "thisw0rldwasn3v3rg00d",
        "user[password_confirmation]": "mismatch_on_purpose",
    }
    response = await web.post(api_url, data=payload, headers=reg_headers)
    data = response.json()
    errors = data.get("errors", {})
    if "has already been taken" in str(errors.get("email", [])):
        return True
    if errors and "email" not in errors:
        return False
