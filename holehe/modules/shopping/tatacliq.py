from holehe.web import Used, site


@site("tatadigital.com", "register")
async def tatacliq(email, web):
    url = "https://api.tatadigital.com/api/v2/sso/check-email"
    payload = {"email": email, "sendOtp": False}
    headers = {
        "User-Agent": "okhttp/5.2.0",
        "client_id": "TATACLIQ-ANDROID-APP",
        "appversion": "103.22.0",
        "appplatform": "android",
        "content-type": "application/json; charset=UTF-8",
    }
    response = await web.post(url, json=payload, headers=headers)
    if response.status_code == 200:
        data = response.json()
        user_type = data.get("userType")
        email_enrolled = data.get("emailEnrolled")
        if user_type in ["existing", "migrated"] or email_enrolled is True:
            extra = {}
            if user_type:
                extra["user_type"] = user_type
            if email_enrolled is not None:
                extra["email_enrolled"] = email_enrolled
            if data.get("emailVerified") is not None:
                extra["email_verified"] = data["emailVerified"]
            if data.get("phoneMasked"):
                extra["phoneNumber"] = data["phoneMasked"]
            return Used(**extra)
        if user_type == "new" or data.get("message") == "User is not found":
            return False
