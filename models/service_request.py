"""Domain model for a campus service request (Day 8: OOP).

Defines the ServiceRequest class, its validated attributes, and methods for
dictionary serialization/deserialization and readable display.
"""

from utils.validators import (
    ALLOWED_CATEGORIES,
    DEFAULT_STATUS,
    REQUIRED_REQUEST_FIELDS,
    validate_non_empty_text,
    validate_priority,
    validate_status,
)


def _validate_category_name(value: str) -> str:
    """Validate that a category name belongs to ALLOWED_CATEGORIES."""
    is_valid, clean_value = validate_non_empty_text(value, "Category")
    if not is_valid:
        raise ValueError(clean_value)

    for category in ALLOWED_CATEGORIES:
        if clean_value.lower() == category.lower():
            return category

    allowed_text = ", ".join(ALLOWED_CATEGORIES)
    raise ValueError(
        f"Invalid category '{clean_value}'. Allowed values: {allowed_text}."
    )


def _require_text(value: str, field_name: str) -> str:
    """Validate a required text attribute and return its stripped value."""
    is_valid, result = validate_non_empty_text(value, field_name)
    if not is_valid:
        raise ValueError(result)
    return result


class ServiceRequest:
    """Represents a single campus service request record."""

    def __init__(
        self,
        request_id: str,
        requester_name: str,
        department: str,
        category: str,
        location: str,
        description: str,
        priority: str,
        status: str = DEFAULT_STATUS,
    ) -> None:
        """Initialize and validate a ServiceRequest instance."""
        self.request_id = _require_text(request_id, "Request ID").upper()
        self.requester_name = _require_text(requester_name, "Requester name")
        self.department = _require_text(department, "Department")
        self.category = _validate_category_name(category)
        self.location = _require_text(location, "Location")
        self.description = _require_text(description, "Description")

        is_valid_priority, clean_priority = validate_priority(priority)
        if not is_valid_priority:
            raise ValueError(clean_priority)
        self.priority = clean_priority

        is_valid_status, clean_status = validate_status(status)
        if not is_valid_status:
            raise ValueError(clean_status)
        self.status = clean_status

    def update_status(self, new_status: str) -> None:
        """Update the request status after validating against allowed values."""
        is_valid, clean_status = validate_status(new_status)
        if not is_valid:
            raise ValueError(clean_status)
        self.status = clean_status

    def to_dict(self) -> dict[str, str]:
        """Convert this ServiceRequest object into a plain dictionary."""
        return {
            "request_id": self.request_id,
            "requester_name": self.requester_name,
            "department": self.department,
            "category": self.category,
            "location": self.location,
            "description": self.description,
            "priority": self.priority,
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, data: object) -> "ServiceRequest":
        """Construct a validated ServiceRequest from a dictionary record.

        Raises ValueError if data is not a dict, is missing required fields,
        or contains invalid field values.
        """
        if not isinstance(data, dict):
            raise ValueError("Request record must be a JSON object.")

        missing_fields = [
            field for field in REQUIRED_REQUEST_FIELDS if field not in data
        ]
        if missing_fields:
            missing_text = ", ".join(missing_fields)
            raise ValueError(
                f"Request record is missing required field(s): {missing_text}."
            )

        for field in REQUIRED_REQUEST_FIELDS:
            if not isinstance(data[field], str):
                raise ValueError(
                    f"Field '{field}' in request record must be a string."
                )

        return cls(
            request_id=data["request_id"],
            requester_name=data["requester_name"],
            department=data["department"],
            category=data["category"],
            location=data["location"],
            description=data["description"],
            priority=data["priority"],
            status=data["status"],
        )

    def __str__(self) -> str:
        """Return a readable single-line summary of the service request."""
        return (
            f"[{self.request_id}] {self.category} | {self.priority} | "
            f"{self.status} - {self.requester_name} ({self.location})"
        )

    def __repr__(self) -> str:
        """Return an unambiguous developer representation."""
        return (
            f"ServiceRequest(request_id={self.request_id!r}, "
            f"requester_name={self.requester_name!r}, "
            f"category={self.category!r}, priority={self.priority!r}, "
            f"status={self.status!r})"
        )
