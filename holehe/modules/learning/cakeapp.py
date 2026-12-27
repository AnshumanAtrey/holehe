from holehe.web import site


@site("mycake.me", "register")
async def cakeapp(email, web):
    url = "https://api.cakeapp.me/gw/auth/email/validate"
    params = {
        "timezone": "330",
        "lang": "en",
        "languageToLearn": "en",
        "appVersion": "6.8.0",
        "os": "android",
        "osVersion": "11",
        "email": email,
    }
    headers = {"User-Agent": "okhttp/4.12.0"}
    response = await web.get(url, params=params, headers=headers)
    if response.status_code == 200:
        data = response.json()
        result_status = data.get("result", "")
        if result_status == "SUCCESS":
            inner_data = data.get("data", {})
            has_error = inner_data.get("hasError")
            if has_error is False:
                return False
            elif has_error is True and inner_data.get("errorType") == "DUPLICATED":
                return True
