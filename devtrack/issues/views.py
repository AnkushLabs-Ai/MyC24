import json
import random
from pathlib import Path
from django.conf import settings
from django.http import JsonResponse

from issues.models import Reporter, create_issue_from_payload


BASE_DIR = Path(settings.BASE_DIR)
REPORTERS_FILE = BASE_DIR / "devtrack" / "reporters.json"
ISSUES_FILE = BASE_DIR / "devtrack" / "issues.json"


def _load_json_list(file_path: Path) -> list[dict]:
    if not file_path.exists():
        return []
    with file_path.open("r", encoding="utf-8") as f:
        content = f.read().strip()
        if not content:
            return []
        data = json.loads(content)
        return data if isinstance(data, list) else []


def _save_json_list(file_path: Path, items: list[dict]) -> None:
    with file_path.open("w", encoding="utf-8") as f:
        json.dump(items, f, indent=2)


def _next_id(items: list[dict]) -> int:
    if not items:
        return 1
    max_id = max(
        (
            item.get("id", 0)
            for item in items
            if isinstance(item.get("id"), int) and not isinstance(item.get("id"), bool)
        ),
        default=0,
    )
    return max_id + 1


def _get_reporter_ids(reporters: list[dict]) -> list[int]:
    return [
        r.get("id")
        for r in reporters
        if isinstance(r.get("id"), int)
        and not isinstance(r.get("id"), bool)
        and r.get("id") > 0
    ]


def _parse_body(request):
    try:
        return json.loads(request.body.decode("utf-8")), None
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None, JsonResponse({"error": "Invalid JSON payload"}, status=400)


def reporters_view(request):
    if request.method == "GET":
        reporters = _load_json_list(REPORTERS_FILE)
        raw_id = request.GET.get("id")

        if raw_id is not None:
            try:
                target_id = int(raw_id)
            except ValueError:
                return JsonResponse({"error": "Invalid reporter id"}, status=400)

            for reporter in reporters:
                if reporter.get("id") == target_id:
                    return JsonResponse(reporter, status=200)
            return JsonResponse({"error": "Reporter not found"}, status=404)

        return JsonResponse(reporters, safe=False, status=200)

    if request.method == "POST":
        data, err = _parse_body(request)
        if err:
            return err

        reporters = _load_json_list(REPORTERS_FILE)
        next_reporter_id = _next_id(reporters)

        reporter = Reporter(
            id=next_reporter_id,
            name=data.get("name", ""),
            email=data.get("email", ""),
            team=data.get("team", ""),
        )
        try:
            reporter.validate(existing_reporters=reporters)
        except ValueError as exc:
            return JsonResponse({"error": str(exc)}, status=400)

        record = reporter.to_dict()
        reporters.append(record)
        _save_json_list(REPORTERS_FILE, reporters)
        return JsonResponse(record, status=201)

    return JsonResponse({"error": "Method not allowed"}, status=405)


def issues_view(request):
    if request.method == "GET":
        issues = _load_json_list(ISSUES_FILE)
        raw_id = request.GET.get("id")
        status_filter = request.GET.get("status")

        if raw_id is not None:
            try:
                target_id = int(raw_id)
            except ValueError:
                return JsonResponse({"error": "Invalid issue id"}, status=400)

            for issue in issues:
                if issue.get("id") == target_id:
                    return JsonResponse(issue, status=200)
            return JsonResponse({"error": "Issue not found"}, status=404)

        if status_filter is not None:
            filtered = [
                issue for issue in issues if issue.get("status") == status_filter
            ]
            return JsonResponse(filtered, safe=False, status=200)

        return JsonResponse(issues, safe=False, status=200)

    if request.method == "POST":
        data, err = _parse_body(request)
        if err:
            return err

        reporters = _load_json_list(REPORTERS_FILE)
        reporter_ids = _get_reporter_ids(reporters)
        if not reporter_ids:
            return JsonResponse({"error": "No reporters available"}, status=404)

        if "reporter_id" in data and data.get("reporter_id") is not None:
            reporter_id = data.get("reporter_id")
            if reporter_id not in reporter_ids:
                return JsonResponse({"error": "Reporter not found"}, status=404)
        else:
            reporter_id = random.choice(reporter_ids)

        payload = {**data, "reporter_id": reporter_id}
        issues = _load_json_list(ISSUES_FILE)
        next_issue_id = _next_id(issues)

        try:
            issue_obj = create_issue_from_payload(
                payload,
                issue_id=next_issue_id,
                existing_issues=issues,
            )
        except ValueError as exc:
            return JsonResponse({"error": str(exc)}, status=400)

        record = issue_obj.to_dict()
        record["message"] = issue_obj.describe()
        issues.append(record)
        _save_json_list(ISSUES_FILE, issues)
        return JsonResponse(record, status=201)

    return JsonResponse({"error": "Method not allowed"}, status=405)