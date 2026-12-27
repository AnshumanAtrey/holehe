import re

from holehe.web import NoAnswer, site


@site("girlslife.com", "register")
async def girlslife(email, web):
    url = "https://girlslife.com/register/"
    show_url = "https://girlslife.com/register/"
    headers = {"origin": "https://girlslife.com", "referer": show_url}
    init_res = await web.get(url, headers=headers)
    if init_res.status_code != 200:
        raise NoAnswer(f"Failed to load register page: {init_res.status_code}")
    nonce_match = re.search('name="_wpnonce" value="([^"]+)"', init_res.text)
    if not nonce_match:
        raise NoAnswer("Failed to parse response")
    nonce = nonce_match.group(1)
    payload = {
        "user_email-291233": email,
        "user_password-291233": "",
        "confirm_user_password-291233": "",
        "birth_date-291233": "",
        "streetaddress-291233": "Miami-1",
        "zip_code-291233": "6281",
        "form_id": "291233",
        "um_request": "",
        "_wpnonce": nonce,
        "_wp_http_referer": "/register/",
    }
    response = await web.post(url, data=payload, headers=headers)
    response_text = response.text
    if "Password is required" in response_text and "The email you entered is incorrect" not in response_text:
        return False
    if "The email you entered is incorrect" in response_text:
        return True
