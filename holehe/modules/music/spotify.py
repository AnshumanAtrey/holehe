from holehe.web import site


@site("spotify.com", "register")
async def spotify(email, web):
    get_url = "https://www.spotify.com/in-en/signup"
    get_headers = {"referer": "https://www.spotify.com/us/signup"}
    await web.get(get_url, headers=get_headers)
    post_url = "https://spclient.wg.spotify.com/signup/public/v2/account/validate"
    payload = {
        "fields": [{"field": "FIELD_EMAIL", "value": email}],
        "client_info": {
            "api_key": "a1e486e2729f46d6bb368d6b2bcda326",
            "app_version": "v2",
            "capabilities": [1],
            "installation_id": "3740cfb5-c76f-4ae9-9a94-f0989d7ae5a4",
            "platform": "www",
            "client_id": "",
        },
        "tracking": {
            "creation_flow": "",
            "creation_point": "https://www.spotify.com/us/signup",
            "referrer": "",
            "origin_vertical": "",
            "origin_surface": "",
        },
    }
    post_headers = {
        "Content-Type": "application/json",
        "origin": "https://www.spotify.com",
        "referer": "https://www.spotify.com/",
    }
    response = await web.post(post_url, json=payload, headers=post_headers)
    data = response.json()
    if "error" in data and "already_exists" in data["error"]:
        return True
    elif "success" in data:
        return False
