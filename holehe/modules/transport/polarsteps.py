import secrets

from holehe.web import site


@site("polarsteps.com", "register")
async def polarsteps(email, web):
    url = "https://www.polarsteps.com/api/users/validation/unique"
    payload = {"field": "email", "value": email}
    device_id = secrets.token_hex(8)
    headers = {
        "User-Agent": "Polarsteps/10.6.0 (com.polarsteps; build:2000010449; Android 33)",
        "polarsteps-api-version": "73",
        "polarsteps-user-language": "en-US",
        "polarsteps-app-version-code": "2000010449",
        "polarsteps-app-version": "10.6.0",
        "polarsteps-device-platform": "1",
        "polarsteps-device-id": device_id,
        "polarsteps-device-name": "Samsung%20SM-G973F",
    }
    response = await web.post(url, data=payload, headers=headers)
    data = response.json()
    if data.get("is_unique") is False:
        return True
    if data.get("is_unique") is True:
        return False
