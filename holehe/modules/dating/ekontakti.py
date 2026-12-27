from holehe.web import NoAnswer, site


@site("e-kontakti.fi", "register")
async def ekontakti(email, web):
    response = await web.post("https://e-kontakti.fi/api/members/validate-email-address", json={"text": email})
    if response.status_code != 200:
        raise NoAnswer(f"Unexpected validation status: {response.status_code}")
    data = response.json()
    if isinstance(data, dict) and isinstance(data.get("response"), dict):
        availability = data["response"]
        if availability.get("addressIncorrectFormat") is True:
            raise NoAnswer("Invalid e-kontakti email format")
        if availability.get("addressIncorrectFormat") is False:
            if availability.get("addressAlreadyInUse") is True:
                return True
            if availability.get("addressAlreadyInUse") is False:
                return False
