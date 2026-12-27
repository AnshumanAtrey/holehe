import urllib.parse

from holehe.web import NoAnswer, site


@site("figma.com", "register")
async def figma(email, web):
    encoded_email = urllib.parse.quote(email)
    url = f"https://www.figma.com/api/session/available_auth_methods?email={encoded_email}&form_intent=sign_up"
    headers = {"Referer": "https://www.figma.com/signup", "Accept": "application/json, text/plain, */*"}
    response = await web.get(url, headers=headers)
    if response.status_code != 200:
        raise NoAnswer(f"Unexpected response status (HTTP {response.status_code})")
    data = response.json()
    if data.get("error") is True:
        raise NoAnswer(f"Figma API returned error: {data.get('message')}")
    meta = data.get("meta", {})
    available_methods = meta.get("available_methods", [])
    if "sign_in" in available_methods:
        return True
    if "sign_up" in available_methods:
        return False
