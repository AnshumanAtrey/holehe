import re

from holehe.web import NoAnswer, site


@site("fitnessblender.com", "register")
async def fitnessblender(email, web):
    base_url = "https://www.fitnessblender.com"
    api_url = "https://www.fitnessblender.com/api/v1/validate/unique-email"
    headers = {
        "Accept": "application/json, text/plain, */*",
        "Origin": "https://www.fitnessblender.com",
        "Referer": "https://www.fitnessblender.com/join",
        "X-Requested-With": "XMLHttpRequest",
    }
    r_init = await web.get(base_url, headers=headers)
    if r_init.status_code != 200:
        raise NoAnswer(f"Handshake failed: {r_init.status_code}")
    csrf_token = web.cookies.get("XSRF-TOKEN")
    if not csrf_token:
        match = re.search('csrfToken:\\s*"([^"]+)"', r_init.text)
        if match:
            csrf_token = match.group(1)
    if not csrf_token:
        raise NoAnswer("CSRF token not found")
    headers["x-csrf-token"] = csrf_token
    headers["Content-Type"] = "application/json"
    payload = {"email": email, "force": 0}
    response = await web.post(api_url, json=payload, headers=headers)
    if response.status_code == 419:
        raise NoAnswer("CSRF Mismatch/Expired (419)")
    data = response.json()
    status = data.get("status")
    message = data.get("message", "").lower()
    if status == "error" and "already registered" in message:
        return True
    elif status == "success" and message == "ok":
        return False
