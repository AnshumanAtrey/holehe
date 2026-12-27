from holehe.web import NoAnswer, site


@site("faproulette.co", "register")
async def faproulette(email, web):
    response = await web.post(
        "https://faproulette.co/api/userCheckEmail",
        data={"email": email, "timeoutID": 1},
        headers={"Origin": "https://faproulette.co", "X-Requested-With": "XMLHttpRequest"},
    )
    data = response.json()
    if data.get("success") == 1:
        return False
    if data.get("error") == "Email address is already in use.":
        return True
    if "different provider" in data.get("error", ""):
        raise NoAnswer("does not take addresses at this mail provider")
