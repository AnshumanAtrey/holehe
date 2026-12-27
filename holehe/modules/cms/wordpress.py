from holehe.web import Blocked, NoAnswer, Used, site


@site("wordpress.com", "register")
async def wordpress(email, web):
    url = f"https://public-api.wordpress.com/rest/v1.1/users/{email}/auth-options"
    params = {"http_envelope": "1"}
    headers = {"Accept": "application/json", "referer": "https://public-api.wordpress.com/wp-admin/rest-proxy/?v=2.0"}
    response = await web.get(url, params=params, headers=headers)
    if response.status_code != 200:
        raise NoAnswer(f"WordPress API returned status {response.status_code}")
    data = response.json()
    inner_code = data.get("code")
    body = data.get("body", {})
    inner_error = body.get("error")
    if inner_error == "login_auth_options_throttled":
        raise Blocked("is limiting this connection for half an hour")
    if inner_code == 200:
        return True
    if inner_code == 403 and inner_error == "email_login_not_allowed":
        return Used(**{"login_method": "username only"})
    if inner_code == 404 and inner_error == "unknown_user":
        return False
