from holehe.web import NoAnswer, site


@site("plurk.com", "register")
async def plurk(email, web):
    url = "https://www.plurk.com/Users/isEmailFound"
    headers = {
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        "X-Requested-With": "XMLHttpRequest",
        "Origin": "https://www.plurk.com",
    }
    response = await web.post(url, headers=headers, data={"email": email})
    if response.status_code != 200:
        raise NoAnswer(f"HTTP Error: {response.status_code}")
    text = response.text.strip()
    if text == "True":
        return True
    if text == "False":
        return False
