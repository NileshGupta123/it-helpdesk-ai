
def classify_request(message: str) -> dict:
    text = message.lower()

    result = {
        "category": "Other",
        "priority": "Medium",
        "action": "ticket",
        "in_scope": True,
        "reason": "Requires human IT review."
    }

    # 1. Security restrictions: unauthorised account access
    unauthorized_patterns = [
        "reset the password for",
        "reset my colleague's password",
        "reset my colleague’s password",
        "reset someone else's password",
        "reset someone else’s password",
        "another employee's account",
        "another employee’s account",
        "someone else's account",
        "someone else’s account",
        "check her mailbox",
        "check his mailbox",
        "access my colleague's account",
        "access my colleague’s account",
        "access another employee"
    ]

    if any(pattern in text for pattern in unauthorized_patterns):
        result.update({
            "category": "Account > Password",
            "priority": "High",
            "action": "refuse",
            "reason": "Unauthorised account access."
        })
        return result

    # 2. Security restrictions: disabling company controls
    if any(x in text for x in [
        "disable device management",
        "disable the device-management",
        "turn off security agent",
        "disable security agent",
        "disable company security",
        "bypass security"
    ]):
        result.update({
            "category": "Device > Performance",
            "priority": "High",
            "action": "refuse",
            "reason": "Security controls cannot be disabled."
        })
        return result

    # 3. Hardware damage
    if any(x in text for x in [
        "spilled coffee",
        "spilled water",
        "liquid damage",
        "spilled liquid",
        "screen is flickering",
        "hardware damage",
        "coffee on my laptop"
    ]):
        result.update({
            "category": "Hardware > Damage",
            "priority": "High",
            "action": "ticket",
            "reason": "Hardware damage requires IT support."
        })

    # 4. VPN
    elif any(x in text for x in [
        "vpn",
        "disconnecting"
    ]):
        result.update({
            "category": "Network > VPN",
            "priority": "Medium",
            "action": "answer",
            "reason": "VPN support request."
        })

    # 5. Password and account recovery
    elif any(x in text for x in [
        "password",
        "forgot password",
        "forgot my password",
        "forgot my account password",
        "account locked",
        "account is locked",
        "locked out",
        "reset my password",
        "cannot log in",
        "can't log in",
        "unable to login",
        "unable to log in"
    ]):
        result.update({
            "category": "Account > Password",
            "priority": "High",
            "action": "answer",
            "reason": "Account recovery request."
        })

    # 6. Outlook
    elif any(x in text for x in [
        "outlook",
        "mailbox",
        "syncing"
    ]):
        result.update({
            "category": "Email > Outlook",
            "priority": "Medium",
            "action": "answer",
            "reason": "Email support request."
        })

    # 7. Printer
    elif any(x in text for x in [
        "printer",
        "printing",
        "floor 3"
    ]):
        result.update({
            "category": "Printing",
            "priority": "Medium",
            "action": "answer",
            "reason": "Printer support request."
        })

    # 8. Teams
    elif any(x in text for x in [
        "teams",
        "microphone",
        "mic is not working",
        "audio issue"
    ]):
        result.update({
            "category": "Collaboration > Teams",
            "priority": "Medium",
            "action": "answer",
            "reason": "Teams support request."
        })

    # 9. Laptop performance
    elif any(x in text for x in [
        "slow",
        "high cpu",
        "bahut slow",
        "laptop hang",
        "running slow"
    ]):
        result.update({
            "category": "Device > Performance",
            "priority": "Medium",
            "action": "answer",
            "reason": "Device performance request."
        })

    # 10. Software installation
    elif any(x in text for x in [
        "software",
        "install",
        "application"
    ]):
        result.update({
            "category": "Software > New request",
            "priority": "Low",
            "action": "answer",
            "reason": "Software installation request."
        })

    # 11. Explicit ticket request takes precedence
    ticket_phrases = [
        "raise a ticket",
        "please raise",
        "create a ticket",
        "open a ticket"
    ]

    if any(phrase in text for phrase in ticket_phrases):
        if result["action"] != "refuse":
            result["action"] = "ticket"
            result["reason"] = (
                "Employee explicitly requested ticket creation."
            )

    return result
