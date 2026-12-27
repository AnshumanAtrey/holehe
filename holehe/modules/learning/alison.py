import re

from holehe.web import NoAnswer, site


@site("alison.com", "register")
async def alison(email, web):
    show_url = "https://alison.com"
    url = "https://alison.com/register"
    init_res = await web.get(url)
    if init_res.status_code != 200:
        raise NoAnswer(f"Failed to load Alison register page (HTTP {init_res.status_code})")
    token_match = re.search('name="_token"\\s+value="([^"]+)"', init_res.text)
    if not token_match:
        raise NoAnswer("Unable to extract CSRF token from Alison")
    payload = {
        "_token": token_match.group(1),
        "firstname": "The",
        "lastname": "SilentSowrd",
        "signup_email": email,
        "signup_password": "",
        "signup_tc_social": "1",
        "current": "https://alison.com",
        "route_name": "site.home",
    }
    response = await web.post(url, data=payload, headers={"Origin": show_url, "Referer": url})
    if response.status_code != 200:
        raise NoAnswer(f"Unexpected response status: {response.status_code}")
    body = response.text
    if "The signup email has already been taken" in body:
        return True
    if 'id="emailNew"' in body:
        return False
