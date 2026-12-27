import json

from holehe.web import NoAnswer, site


@site("canva.com", "login")
async def canva(email, web):
    url = "https://www.canva.com/_ajax/authnflow/user-authentication-methods"
    headers = {
        "Referer": "https://www.canva.com/login",
        "X-Requested-With": "XMLHttpRequest",
        "Content-Type": "application/json",
        "Accept": "application/json, text/plain, */*",
    }
    payload = {"C": "Linux / Chrome", "A?": "E", "L": email}
    response = await web.post(url, json=payload, headers=headers)
    if response.status_code != 200:
        raise NoAnswer(f"Unexpected response status (HTTP {response.status_code})")
    raw_text = response.text
    start_idx = raw_text.find("{")
    end_idx = raw_text.rfind("}")
    if start_idx == -1 or end_idx == -1:
        raise NoAnswer("Invalid JSON response from Canva")
    data = json.loads(raw_text[start_idx : end_idx + 1])
    action_type = data.get("B", {}).get("A?")
    if action_type == "A":
        return True
    if action_type == "B":
        return False
