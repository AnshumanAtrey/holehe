import html
import re

from holehe.web import NoAnswer, Used, site


@site("nytimes.com", "register")
async def nytimes(email, web):
    login_url = "https://myaccount.nytimes.com/auth/enter-email?response_type=cookie&client_id=vi&redirect_uri=https%3A%2F%2Fwww.nytimes.com"
    check_url = "https://myaccount.nytimes.com/svc/lire_ui/authorize-email/check"
    init_res = await web.get(login_url)
    if init_res.status_code != 200:
        raise NoAnswer(f"Failed to access NYT login page: {init_res.status_code}")
    token_match = re.search('authToken(?:&quot;|"|\\\\")\\s*:\\s*(?:&quot;|"|\\\\")([^&"\\\\]+)', init_res.text)
    if not token_match:
        raise NoAnswer("Couldn't find the auth_token in the page")
    auth_token = html.unescape(token_match.group(1))
    payload = {
        "email": email,
        "abraTests": '{"AUTH_new_regilite_flow":"1_Variant","AUTH_FORGOT_PASS_LIRE":"1_Variant"}',
        "auth_token": auth_token,
        "form_view": "enterEmail",
        "environment": "production",
    }
    api_headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "req-details": "[[it:lui]]",
        "Origin": "https://myaccount.nytimes.com",
        "Referer": login_url,
    }
    response = await web.post(check_url, json=payload, headers=api_headers)
    if response.status_code != 200:
        raise NoAnswer(f"API acted up: {response.status_code}")
    res_data = response.json()
    data = res_data.get("data", {})
    further_action = data.get("further_action", "")
    if further_action == "show-login":
        return True
    if further_action == "show-new-regilite":
        return Used(account="without a password")
    if further_action == "show-welcome-back":
        return Used(
            **{
                "login_method": "SSO",
                "sso_provider": data.get("provider"),
                "sso_methods": data.get("ssoMethodsCount"),
            }
        )
    if further_action == "show-register":
        return False
