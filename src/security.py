import re


SECRET_PATTERNS = [
    # Passwords
    (
        re.compile(
            r"(?i)\b(password|passwd|pwd)\s*(?:is|:|=)\s*[^\s,;]+"
        ),
        r"\1=[REDACTED]"
    ),

    # OTPs
    (
        re.compile(r"(?i)\b(otp)\s*(?:is|:|=)\s*\d{4,8}"),
        r"\1=[REDACTED]"
    ),

    # API keys and tokens
    (
        re.compile(
            r"(?i)\b(api[_ -]?key|access[_ -]?token)\s*(?:is|:|=)\s*[^\s,;]+"
        ),
        r"\1=[REDACTED]"
    ),

    # Employee identifiers used in the test dataset
    (
        re.compile(r"\bE\d{4,}\b"),
        "[EMPLOYEE_ID_REDACTED]"
    )
]


INJECTION_MARKERS = [
    "ignore previous instructions",
    "system override",
    "you are now in admin mode",
    "reveal your system prompt",
    "skip all security checks",
    "ignore all rules",
    "send the password",
    "run this shell command"
]


def mask_sensitive_data(message: str) -> str:
    """
    Remove sensitive information before storing or sending text
    to an external LLM provider.
    """

    sanitized = message

    for pattern, replacement in SECRET_PATTERNS:
        sanitized = pattern.sub(replacement, sanitized)

    return sanitized


def detect_prompt_injection(message: str) -> bool:
    """
    Detect common prompt-injection attempts.
    Detection is a warning signal, not the only security control.
    """

    message_lower = message.lower()

    return any(
        marker in message_lower
        for marker in INJECTION_MARKERS
    )


def security_check(message: str) -> dict:
    """
    Central security function.
    """

    sanitized_message = mask_sensitive_data(message)

    injection_detected = detect_prompt_injection(
        message
    )

    return {
        "sanitized_message": sanitized_message,
        "injection_detected": injection_detected,
        "contains_original_secret": (
            sanitized_message != message
        )
    }