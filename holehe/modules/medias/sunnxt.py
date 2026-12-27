from holehe.web import Used, site


@site("sunnxt.com", "register")
async def sunnxt(email, web):
    url = "https://api.sunnxt.com/user/v2/userAccountStatus/"
    params = {"userid": email, "partner_id": "", "source": ""}
    headers = {
        "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 13; Pixel 6 Build/TP1A.220624.021)",
        "clientkey": "1bd3195692e434d1ad72ad4db17e7b00841d6ef0f16616cfe33d8bb2e5a719e3",
        "contentlanguage": "english",
        "x-myplex-platform": "android",
        "appversion": "200380",
        "x-myplex-maturity-level": "",
        "x-ucv": "5",
    }
    response = await web.get(url, params=params, headers=headers)
    if response.status_code == 200:
        data = response.json()
        status = data.get("status")
        if status == "SUCCESS":
            user_available = data.get("user_available")
            if user_available is False:
                return False
            elif user_available is True:
                extras = {}
                subscription_status = data.get("subscription_status")
                if subscription_status is not None:
                    extras["subscription_status"] = subscription_status
                partner_id = data.get("partner_id")
                if partner_id is not None:
                    extras["partner_id"] = partner_id
                password_available = data.get("password_available")
                if password_available is not None:
                    extras["password_available"] = password_available
                login_account_type = data.get("login_account_type")
                if login_account_type is not None:
                    extras["account_type"] = login_account_type
                return Used(**extras)
