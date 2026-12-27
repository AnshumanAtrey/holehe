from holehe.web import NoAnswer, site

BASE_URL = "https://medal.tv"


@site("medal.tv", "register")
async def medal(email, web):
    response = await web.post(f"{BASE_URL}/api/users/email", json={"email": email})
    if response.status_code != 200:
        raise NoAnswer(f"Unexpected response status: {response.status_code}")
    data = response.json()
    if data.get("valid") is not True:
        raise NoAnswer("Medal rejected the email")
    if data.get("exists") is True:
        return True
    if data.get("exists") is False:
        return False
