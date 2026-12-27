from holehe.web import NoAnswer, site


@site("devrant.com", "login")
async def devrant(email, web):
    headers = {
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        "X-Requested-With": "XMLHttpRequest",
        "Origin": "https://devrant.com",
        "Referer": "https://devrant.com/feed/top/month?login=1",
    }
    payload = {
        "app": "3",
        "type": "1",
        "email": email,
        "username": "",
        "password": "",
        "guid": "",
        "plat": "3",
        "sid": "",
        "seid": "",
    }
    response = await web.post("https://devrant.com/api/users", headers=headers, data=payload)
    if response.status_code != 200:
        raise NoAnswer(f"Unexpected status code: {response.status_code}")
    data = response.json()
    error_msg = data.get("error", "")
    if error_msg == "The email specified is already registered to an account.":
        return True
    if data.get("error_field") == "username":
        return False
