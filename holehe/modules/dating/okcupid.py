import secrets

from holehe.web import NoAnswer, site


@site("okcupid.com", "login")
async def okcupid(email, web):
    token_url = "https://e2p-okapi.api.okcupid.com/graphql/AnonAuthToken"
    validate_url = "https://e2p-okapi.api.okcupid.com/graphql/ValidateEmail"
    device_id = secrets.token_hex(11)
    headers = {
        "User-Agent": "Android 115.1.0",
        "Accept": "application/json",
        "Content-Type": "application/json",
        "x-apollo-operation": "AnonAuthToken",
        "x-okcupid-device-id": f"Android; Pixel 6; 13; {device_id};",
        "x-okcupid-app": "OkCupid Android App 115.1.0",
        "x-okcupid-platform": "Android",
        "x-okcupid-version": "115.1.0",
        "x-okcupid-locale": "en-US",
        "x-match-useragent": "OkCupid/115.1.0 REL/13",
        "x-okcupid-auth-v": "1",
        "x-okcupid-emulator": "false",
        "x-emb-path": "/graphql/AnonAuthToken",
    }
    payload_token = {
        "operationName": "AnonAuthToken",
        "variables": {"input": {"deviceId": device_id, "siteCode": 36}},
        "query": "mutation AnonAuthToken($input: AuthAnonymousInput!) { authAnonymous(input: $input) { token } }",
        "extensions": {"clientLibrary": {"name": "apollo-kotlin", "version": "4.4.3"}},
    }
    token_resp = await web.post(token_url, json=payload_token, headers=headers)
    if token_resp.status_code != 200:
        raise NoAnswer(f"Unexpected token status: {token_resp.status_code}")
    token_data = token_resp.json()
    token = token_data.get("data", {}).get("authAnonymous", {}).get("token")
    if not token:
        raise NoAnswer("Could not obtain anonymous auth token")
    headers_validate = headers.copy()
    headers_validate["authorization"] = token
    headers_validate["x-apollo-operation"] = "ValidateEmail"
    headers_validate["x-emb-path"] = "/graphql/ValidateEmail"

    payload = {
        "operationName": "ValidateEmail",
        "variables": {"email": email},
        "query": "query ValidateEmail($email: String!) { auth { isEmailValid(email: $email) } }",
        "extensions": {"clientLibrary": {"name": "apollo-kotlin", "version": "4.4.3"}},
    }
    response = await web.post(validate_url, json=payload, headers=headers_validate)
    if response.status_code != 200:
        raise NoAnswer(f"Unexpected response status: {response.status_code}")
    is_valid = response.json().get("data", {}).get("auth", {}).get("isEmailValid")
    if is_valid is False:
        return True
    if is_valid is True:
        return False
