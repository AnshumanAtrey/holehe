from holehe.web import NoAnswer, site


@site("wondershare.com", "login")
async def wondershare(email, web):
    csrf_url = "https://accounts.wondershare.com/api/v3/csrf-token"
    inspect_url = "https://accounts.wondershare.com/api/v3/account/inspect"
    headers = {
        "Accept": "application/json, text/plain, */*",
        "x-lang": "en-us",
        "referer": "https://accounts.wondershare.com/m/login?source=&redirect_uri=https://www.wondershare.com/?source=&site=www.wondershare.com&verify=no",
    }
    r_csrf = await web.get(csrf_url, headers=headers)
    if r_csrf.status_code != 200:
        raise NoAnswer(f"Handshake failed: {r_csrf.status_code}")
    token = web.cookies.get("req_identity")
    if not token:
        raise NoAnswer("req_identity cookie missing from handshake")
    inspect_headers = headers.copy()
    inspect_headers.update(
        {
            "x-csrf-token": token,
            "Content-Type": "application/json",
            "origin": "https://accounts.wondershare.com",
            "referer": "https://accounts.wondershare.com/m/register",
        }
    )
    payload = {"email": email}
    response = await web.put(inspect_url, json=payload, headers=inspect_headers)
    if response.status_code != 200:
        raise NoAnswer(f"HTTP Error: {response.status_code}")
    data_final = response.json()
    status_obj = data_final.get("data")
    if not isinstance(status_obj, dict):
        raise NoAnswer("Invalid response data structure")
    status_code = status_obj.get("exist")
    if status_code == 1:
        return True
    elif status_code == 2:
        return False
