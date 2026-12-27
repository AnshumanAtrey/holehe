import contextlib

from holehe.web import NoAnswer, Used, site


@site("dropbox.com", "register")
async def dropbox(email, web):
    show_url = "https://www.dropbox.com"
    check_user_url = f"{show_url}/2/account/check_user_with_email_exists"
    headers = {
        "Referer": show_url,
        "Origin": show_url,
        "Accept": "application/json",
        "Content-Type": "application/json",
    }
    csrf_token_retrieval_response = await web.get(show_url, headers=headers)
    if csrf_token_retrieval_response.status_code != 200:
        raise NoAnswer(f"Failed to access the {show_url}: {csrf_token_retrieval_response.status_code}")
    csrf_token = web.cookies.get("t")
    if not csrf_token:
        raise NoAnswer("CSRF token not retrieved")
    headers["X-CSRF-Token"] = csrf_token
    payload = {"email": email}
    response = await web.post(check_user_url, headers=headers, json=payload)
    if response.status_code != 200:
        reason = None
        with contextlib.suppress(ValueError):
            data = response.json()
            reason = data.get("error", {}).get("error_summary")
        raise NoAnswer(f"HTTP {response.status_code}" + (f": {reason}" if reason else ""))
    data = response.json()
    exists = data.get("exists")
    exists_as_recovery_email = data.get("exists_as_recovery_email")
    has_passkey = data.get("has_passkey")
    for value in (exists, exists_as_recovery_email, has_passkey):
        if not isinstance(value, bool):
            raise NoAnswer("Failed to check, the response structure may have changed.")
    if exists:
        return Used(**{"exists_as_recovery_email": exists_as_recovery_email, "has_passkey": has_passkey})
    if exists_as_recovery_email:
        return Used(**{"exists_as_recovery_email": exists_as_recovery_email})
    return False
