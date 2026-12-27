import uuid

from holehe.web import NoAnswer, site


@site("autobizline.com", "register")
async def secondline(email, web):
    url = "https://autobizline.com/secondline/user/has_user/"
    headers = {"User-Agent": "okhttp/4.10.0"}
    payload = {
        "api_token": "S(FNMSLDFKSD)FLKSlsdflkladf09asdfsafdasdf90123iksf=!@*#",
        "from_channel": "android",
        "device_id": str(uuid.uuid4()),
        "user_number": email,
    }
    response = await web.post(url, data=payload, headers=headers)
    if response.status_code == 200:
        data = response.json()
        result_status = data.get("result")
        if result_status == "success":
            has_user = data.get("has_user")
            has_account = data.get("has_account")
            if has_user == "yes" or has_account == "yes":
                return True
            if has_user == "no" and has_account == "no":
                return False
        if result_status == "failed":
            raise NoAnswer("API error / request failed")
