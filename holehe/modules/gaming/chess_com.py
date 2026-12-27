from holehe.web import NoAnswer, site


@site("chess.com", "register")
async def chess_com(email, web):
    url = "https://www.chess.com/rpc/chesscom.authentication.v1.EmailValidationService/Validate"
    payload = {"email": email}
    headers = {
        "Accept": "application/json, text/plain, */*",
        "Content-Type": "application/json",
        "connect-protocol-version": "1",
        "origin": "https://www.chess.com",
        "referer": "https://www.chess.com/register",
    }
    response = await web.post(url, json=payload, headers=headers)
    if response.status_code != 200:
        raise NoAnswer(f"Status {response.status_code}, report is via GitHub issues")
    data = response.json()
    status = data.get("status")
    if status == "EMAIL_STATUS_TAKEN":
        return True
    elif status == "EMAIL_STATUS_AVAILABLE":
        return False
