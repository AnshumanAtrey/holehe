import re

from holehe.web import NoAnswer, site

_REQUIRED_FIELD_ERROR = re.compile(
    '<ul[^>]*\\sclass="[^"]*\\berrorlist\\b[^"]*"[^>]*>\\s*<li>\\s*This field is required\\.\\s*</li>', re.IGNORECASE
)


@site("screener.in", "register")
async def screener(email, web):
    url = "https://www.screener.in/register/"
    headers = {}
    init_res = await web.get(url, headers=headers)
    if init_res.status_code != 200:
        raise NoAnswer(f"HTTP Error: {init_res.status_code}")
    csrf_middleware = re.search('name="csrfmiddlewaretoken" value="([^"]+)"', init_res.text)
    reg_token = re.search('name="token" value="([^"]+)"', init_res.text)
    if not csrf_middleware or not reg_token:
        raise NoAnswer("Unexpected response body structure")
    payload = {
        "csrfmiddlewaretoken": csrf_middleware.group(1),
        "next": "",
        "token": reg_token.group(1),
        "email": email,
        "email2": email,
        "password": "",
    }
    api_headers = headers.copy()
    api_headers.update({"Origin": "https://www.screener.in", "Referer": url})
    response = await web.post(url, data=payload, headers=api_headers)
    if response.status_code != 200:
        raise NoAnswer(f"HTTP Error: {response.status_code}")
    res_text = response.text
    if "User account with this Email already exists" in res_text:
        return True
    if _REQUIRED_FIELD_ERROR.search(res_text):
        return False
