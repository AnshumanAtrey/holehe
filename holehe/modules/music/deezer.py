from holehe.web import NoAnswer, Used, site


@site("deezer.com", "register")
async def deezer(email, web):
    gw_url = "https://www.deezer.com/ajax/gw-light.php"
    headers = {
        "Content-Type": "text/plain;charset=UTF-8",
        "Origin": "https://account.deezer.com",
        "Referer": "https://account.deezer.com/",
    }
    handshake_params = {"method": "deezer.getUserData", "input": "3", "api_version": "1.0", "api_token": ""}
    handshake_payload = {"APP_NAME": "Deezer"}
    r_handshake = await web.post(gw_url, params=handshake_params, json=handshake_payload, headers=headers)
    handshake_data = r_handshake.json()
    api_token = handshake_data.get("results", {}).get("checkForm")
    if not api_token:
        raise NoAnswer("Failed to retrieve api_token (checkForm) from Deezer")
    validate_params = {
        "method": "user_checkRegisterConstraints",
        "input": "3",
        "api_version": "1.0",
        "api_token": api_token,
    }
    validate_payload = {"APP_NAME": "Deezer", "EMAIL": email}
    response = await web.post(gw_url, params=validate_params, json=validate_payload, headers=headers)
    if response.status_code != 200:
        raise NoAnswer(f"HTTP Error: {response.status_code}")
    data = response.json()
    results = data.get("results")
    if not isinstance(results, dict) or "errors" not in results:
        raise NoAnswer("Unexpected response body structure")
    errors = results.get("errors") or {}
    email_error = (errors.get("email") or {}).get("error")
    if email_error == "email_already_used":
        return True
    if email_error == "profile_incomplete":
        return Used(profile="unfinished")
    if not email_error:
        return False
