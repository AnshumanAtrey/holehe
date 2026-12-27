from holehe.web import site


@site("huggingface.co", "register")
async def huggingface(email, web):
    url = "https://huggingface.co/api/check-user-email"
    payload = {"email": email}
    headers = {"referer": "https://huggingface.co/join"}
    response = await web.post(url, json=payload, headers=headers)
    res_text = response.text
    st_code = response.status_code
    if st_code == 200:
        if "already exists" in res_text:
            return True
        if "This email address is available." in res_text:
            return False
