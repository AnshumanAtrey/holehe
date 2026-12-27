import uuid

from holehe.web import site


@site("moz.com", "register")
async def moz(email, web):
    """Moz lists everything wrong with a sign-up. Without a password it can never be a complete one."""
    response = await web.post(
        "https://moz.com/app-api/jsonrpc/user.create.validate",
        json={
            "jsonrpc": "2.0",
            "id": str(uuid.uuid4()),
            "method": "user.create.validate",
            "params": {"data": {"user": {"email": email}}},
        },
        headers={
            "Origin": "https://moz.com",
            "Referer": "https://moz.com/checkout/freetrial/signup/pro_medium/monthly",
        },
    )
    wrong = {(error["data"]["key"], error["data"]["issue"]) for error in response.json()["result"]["errors"]}
    if ("user.email", "param-is-duplicate") in wrong:
        return True
    if wrong == {("user.password", "param-is-missing")}:
        return False
