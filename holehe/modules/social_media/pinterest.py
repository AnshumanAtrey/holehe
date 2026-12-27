import json
import time

from holehe.web import site


@site("pinterest.com", "register")
async def pinterest(email, web):
    url = "https://www.pinterest.com/resource/ApiResource/get/"
    data_str = json.dumps(
        {"options": {"url": "/v3/register/exists/", "data": {"email": email}}, "context": {}}, separators=(",", ":")
    )
    params = {"source_url": "/signup/step1/", "data": data_str, "_": str(int(time.time() * 1000))}
    headers = {
        "Accept": "application/json, text/javascript, */*, q=0.01",
        "x-pinterest-pws-handler": "www/signup/[step].js",
        "x-app-version": "2503cde",
        "x-requested-with": "XMLHttpRequest",
        "x-pinterest-source-url": "/signup/step1/",
        "x-pinterest-appstate": "active",
        "origin": "https://www.pinterest.com",
        "referer": "https://www.pinterest.com/",
    }
    response = await web.get(url, params=params, headers=headers)
    if response.status_code == 200:
        resp_json = response.json()
        resource_response = resp_json.get("resource_response", {})
        exists = resource_response.get("data")
        if exists is True:
            return True
        elif exists is False:
            return False
