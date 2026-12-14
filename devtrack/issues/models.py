from abc import ABC, abstractmethod
from datetime import datetime


VALID_STATUSES = ("open", "in_progress", "resolved", "closed")
VALID_PRIORITIES = ("low", "medium", "high", "critical")


def _is_valid_positive_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _normalize_text(value) -> str:
    return str(value).strip().lower() if value is not None else ""


class BaseEntity(ABC):
    @property
    def id(self) -> int:
        return self._id

    @abstractmethod
    def validate(self, existing_records=None):
        pass

    def to_dict(self):
        data = {}
        for key, value in self.__dict__.items():
            output_key = "id" if key == "_id" else key
            data[output_key] = value
        return data


class Reporter(BaseEntity):
    def __init__(self, id: int, name: str, email: str, team: str):
        self._id = id
        self.name = name
        self.email = email
        self.team = team

    def validate(self, existing_reporters=None):
        if not _is_valid_positive_int(self.id):
            raise ValueError("id must be a positive integer")
        if not self.name or not str(self.name).strip():
            raise ValueError("Name cannot be empty")
        if not self.email or "@" not in str(self.email):
            raise ValueError("Invalid email")
        if not self.team or not str(self.team).strip():
            raise ValueError("Team cannot be empty")

        if existing_reporters:
            target_name = _normalize_text(self.name)
            target_email = _normalize_text(self.email)

            for item in existing_reporters:
                if item.get("id") == self.id:
                    continue
                if (
                    _normalize_text(item.get("name")) == target_name
                    or _normalize_text(item.get("email")) == target_email
                ):
                    raise ValueError("Reporter already exists")


class Issue(BaseEntity):
    def __init__(
        self,
        id: int,
        title: str,
        description: str,
        status="open",
        priority="medium",
        reporter_id=None,
        created_at=None,
    ):
        self._id = id
        self.title = title
        self.description = description
        self.status = status
        self.priority = priority
        self.reporter_id = reporter_id
        self.created_at = created_at if created_at is not None else str(datetime.now())

    def validate(self, existing_issues=None):
        if not _is_valid_positive_int(self.id):
            raise ValueError("id must be a positive integer")
        if not self.title or not str(self.title).strip():
            raise ValueError("Title cannot be empty")
        if self.status not in VALID_STATUSES:
            raise ValueError(
                f"Invalid status '{self.status}'. Must be one of: {', '.join(VALID_STATUSES)}"
            )
        if self.priority not in VALID_PRIORITIES:
            raise ValueError(
                f"Invalid priority '{self.priority}'. Must be one of: {', '.join(VALID_PRIORITIES)}"
            )
        if not _is_valid_positive_int(self.reporter_id):
            raise ValueError("reporter_id must be a positive integer")

        if existing_issues:
            target_title = _normalize_text(self.title)
            target_description = _normalize_text(self.description)
            target_priority = _normalize_text(self.priority)

            for item in existing_issues:
                if item.get("id") == self.id:
                    continue
                if _normalize_text(item.get("title")) == target_title:
                    raise ValueError("Issue already exists")
                if (
                    target_description
                    and _normalize_text(item.get("description")) == target_description
                    and _normalize_text(item.get("priority")) != target_priority
                ):
                    raise ValueError(
                        "Same description cannot be assigned multiple priorities"
                    )

    def describe(self):
        return f"{self.title} [{self.priority}]"


class CriticalIssue(Issue):
    def describe(self):
        return f"[URGENT] {self.title} — needs immediate attention"


class LowPriorityIssue(Issue):
    def describe(self):
        return f"{self.title} — low priority, handle when free"


def create_issue_from_payload(data: dict, issue_id: int, existing_issues=None):
    title = data.get("title", "")
    description = data.get("description", "")
    status = data.get("status", "open")
    priority = data.get("priority", "medium")
    reporter_id = data.get("reporter_id")
    created_at = data.get("created_at")

    if priority == "critical":
        issue = CriticalIssue(
            id=issue_id,
            title=title,
            description=description,
            status=status,
            priority=priority,
            reporter_id=reporter_id,
            created_at=created_at,
        )
    elif priority == "low":
        issue = LowPriorityIssue(
            id=issue_id,
            title=title,
            description=description,
            status=status,
            priority=priority,
            reporter_id=reporter_id,
            created_at=created_at,
        )
    else:
        issue = Issue(
            id=issue_id,
            title=title,
            description=description,
            status=status,
            priority=priority,
            reporter_id=reporter_id,
            created_at=created_at,
        )

    issue.validate(existing_issues=existing_issues)
    return issue