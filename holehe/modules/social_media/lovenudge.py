from holehe.web import site


@site("lovenudgeapp.com", "register")
async def lovenudge(email, web):
    url = "https://api.lovenudgeapp.com/api/register/check"
    params = {"email": email, "time_zone": "UTC", "app_version": "5.2.10"}
    headers = {"User-Agent": "okhttp/4.11.0", "Accept": "application/json", "Content-Type": "application/json"}
    response = await web.get(url, params=params, headers=headers)
    if response.status_code == 200:
        data = response.json()
        if "data" in data:
            if data["data"] is True:
                return True
            elif data["data"] is False:
                return False
