import urllib.parse

from holehe.web import NoAnswer, site


@site("hackthebox.com", "register")
async def hackthebox(email, web):
    register_url = "https://account.hackthebox.com/register"
    api_url = "https://account.hackthebox.com/api/v1/user/email/verify"
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "x-requested-with": "XMLHttpRequest",
        "origin": "https://account.hackthebox.com",
        "referer": "https://account.hackthebox.com/register",
    }
    await web.get(register_url, headers={})
    xsrf_token_encoded = web.cookies.get("XSRF-TOKEN")
    if not xsrf_token_encoded:
        raise NoAnswer("Failed to extract XSRF-TOKEN from HackTheBox")
    xsrf_token = urllib.parse.unquote(xsrf_token_encoded)
    headers["x-xsrf-token"] = xsrf_token
    payload = {"email": email}
    response = await web.post(api_url, json=payload, headers=headers)
    status = response.status_code
    if status == 422:
        resp_data = response.json()
        if "cannot use this email address" in str(resp_data):
            return True
        raise NoAnswer(f"Validation error: {resp_data.get('message')}")
    if status in [200, 204]:
        return False
