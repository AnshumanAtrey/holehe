from urllib.parse import quote

from holehe.web import Used, site


@site("classdojo.com", "register")
async def classdojo(email, web):
    url = f"https://api.classdojo.com/api/user/emailValidation/{quote(email)}"
    params = {"skipDomainValidation": "false"}
    headers = {
        "Accept": "application/json",
        "x-client-identifier": "Android",
        "x-client-version": "8.80.0",
        "x-sign-attachment-urls": "true",
        "x-client-os-version": "33",
        "x-device-id": "fb125fbaf088ff2d",
        "x-client-language": "en-US",
        "x-rn-request": "true",
    }
    response = await web.get(url, params=params, headers=headers)
    if response.status_code == 200:
        data = response.json()
        is_available = data.get("isAvailableForSignUp")
        if is_available is False:
            extra = {}
            if "entityType" in data:
                extra["entity_type"] = data["entityType"]
            if "isPasswordless" in data:
                extra["is_passwordless"] = data["isPasswordless"]
            if "hasMandatorySSO" in data:
                extra["has_mandatory_sso"] = data["hasMandatorySSO"]
            if "oidcProviders" in data and data["oidcProviders"]:
                extra["oidc_providers"] = data["oidcProviders"]
            return Used(**extra)
        elif is_available is True:
            return False
