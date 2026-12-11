"""Input validation helpers for the Campus Helpdesk System.

Contains documented constants and beginner-friendly validation functions
for required text fields, categories, priority levels, and request statuses.
"""

ALLOWED_PRIORITIES = ("Low", "Medium", "High", "Critical")

ALLOWED_CATEGORIES = (
    "IT Support",
    "Maintenance",
    "Hostel",
    "Library",
    "Administration",
)

ALLOWED_STATUSES = ("Pending", "In Progress", "Resolved", "Closed")

DEFAULT_STATUS = "Pending"

REQUIRED_REQUEST_FIELDS = (
    "request_id",
    "requester_name",
    "department",
    "category",
    "location",
    "description",
    "priority",
    "status",
)


def validate_non_empty_text(value: str, field_name: str) -> tuple[bool, str]:
    """Validate that a text field is not empty or whitespace-only.

    Returns (True, cleaned_text) when valid, or (False, error_message)
    when invalid.
    """
    if not isinstance(value, str):
        return False, f"{field_name} must be text."

    cleaned = value.strip()
    if not cleaned:
        return False, f"{field_name} cannot be empty. Please enter a value."

    return True, cleaned


def _validate_from_allowed(
    value: str, allowed_values: tuple[str, ...], field_name: str
) -> tuple[bool, str]:
    """Match a string case-insensitively against an allowed tuple of choices.

    Returns (True, canonical_value) or (False, helpful_error_message).
    """
    allowed_text = ", ".join(allowed_values)
    if not isinstance(value, str):
        return False, f"Invalid {field_name.lower()}. Choose: {allowed_text}."

    cleaned = value.strip()
    if not cleaned:
        return False, f"{field_name} cannot be empty. Choose: {allowed_text}."

    for option in allowed_values:
        if cleaned.lower() == option.lower():
            return True, option

    return False, (
        f"Invalid {field_name.lower()} '{cleaned}'. "
        f"Allowed values: {allowed_text}."
    )


def validate_priority(value: str) -> tuple[bool, str]:
    """Validate that priority matches one of the allowed values."""
    return _validate_from_allowed(value, ALLOWED_PRIORITIES, "Priority")


def validate_status(value: str) -> tuple[bool, str]:
    """Validate that status matches one of the controlled status values."""
    return _validate_from_allowed(value, ALLOWED_STATUSES, "Status")


def validate_category(value: str) -> tuple[bool, str]:
    """Validate that category matches the documented list by number or name.

    Users may enter either the 1-based menu number (e.g., '1') or the
    category name (case-insensitive, e.g., 'IT Support').
    """
    if not isinstance(value, str):
        return False, "Invalid category selection."

    cleaned = value.strip()
    if not cleaned:
        return False, "Category cannot be empty. Please select a category."

    # Allow numeric selection (1..N) from the documented category list.
    if cleaned.isdigit():
        index = int(cleaned) - 1
        if 0 <= index < len(ALLOWED_CATEGORIES):
            return True, ALLOWED_CATEGORIES[index]
        return False, (
            f"Invalid category number '{cleaned}'. "
            f"Enter a number between 1 and {len(ALLOWED_CATEGORIES)}."
        )

    # Allow matching by category name (case-insensitive).
    for category in ALLOWED_CATEGORIES:
        if cleaned.lower() == category.lower():
            return True, category

    allowed_text = ", ".join(ALLOWED_CATEGORIES)
    return False, (
        f"Invalid category '{cleaned}'. "
        f"Select 1-{len(ALLOWED_CATEGORIES)} or one of: {allowed_text}."
    )
