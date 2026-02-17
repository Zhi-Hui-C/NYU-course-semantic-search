"""
Client for the NYU Class Search API at bulletins.nyu.edu/class-search/.
Fetches real-time course details (sections, schedules, instructors, etc.)
"""

import requests
from datetime import datetime
from config import get_settings

settings = get_settings()

API_URL = f"{settings.NYU_CLASS_SEARCH_URL}api/?page=fose"


def get_current_srcdb_codes() -> list[dict]:
    """
    Fetch the available srcdb (semester) codes from the class-search page config.
    Returns list of {"code": "1258", "name": "Fall 2025"} sorted most-recent first.
    """
    # Generate codes for current and recent semesters
    now = datetime.now()
    year = now.year
    codes = []

    # Current year and next year
    for y in [year + 1, year, year - 1]:
        yy = y % 100
        prefix = f"1{yy}"
        codes.extend([
            {"code": f"{prefix}8", "name": f"Fall {y}"},
            {"code": f"{prefix}6", "name": f"Summer {y}"},
            {"code": f"{prefix}4", "name": f"Spring {y}"},
            {"code": f"{prefix}2", "name": f"January {y}"},
        ])

    # Sort by code descending (most recent first)
    codes.sort(key=lambda x: x["code"], reverse=True)
    return codes


def parse_course_code(course_code: str) -> tuple[str, str]:
    """
    Parse course code into subject and catalog number.
    'CSCI-UA 101' -> ('CSCI-UA', '101')
    'MATH-UA 121' -> ('MATH-UA', '121')
    """
    parts = course_code.rsplit(" ", 1)
    if len(parts) == 2:
        return parts[0].strip(), parts[1].strip()
    return course_code, ""


def search_sections(course_code: str, srcdb: str) -> dict | None:
    """
    Search for all sections of a course in a given semester.
    Returns the API response dict or None if the request fails.
    """
    subject, catalog_nbr = parse_course_code(course_code)

    criteria = [{"field": "subject", "value": subject}]
    if catalog_nbr:
        criteria.append({"field": "catalog_nbr", "value": catalog_nbr})

    payload = {
        "other": {"srcdb": srcdb},
        "criteria": criteria,
    }

    try:
        resp = requests.post(
            f"{API_URL}&route=search",
            json=payload,
            timeout=15,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception:
        return None


def get_course_details(course_code: str, srcdb: str) -> dict | None:
    """
    Get detailed information about a course in a given semester.
    Returns details including description, sections, meeting times, etc.
    """
    payload = {
        "group": f"code:{course_code}",
        "key": "",
        "srcdb": srcdb,
        "matched": "",
    }

    try:
        resp = requests.post(
            f"{API_URL}&route=details",
            json=payload,
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()

        # Check for errors
        if "fatal" in data or "error" in data:
            return None

        return data
    except Exception:
        return None


def get_section_detail(course_code: str, srcdb: str, crn: str) -> dict | None:
    """
    Get detailed information about a specific section by CRN.
    """
    payload = {
        "group": f"code:{course_code}",
        "key": f"crn:{crn}",
        "srcdb": srcdb,
        "matched": f"crn:{crn}",
    }

    try:
        resp = requests.post(
            f"{API_URL}&route=details",
            json=payload,
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
        if "fatal" in data or "error" in data:
            return None
        return data
    except Exception:
        return None


def fetch_course_details_multi_semester(course_code: str) -> dict:
    """
    Try multiple semesters to find details for a course.
    Returns the first semester where sections are found, plus all semester results.

    As per PLAN.md: "some courses do not open in all semesters, and we should try
    all semesters within the same year to get the details. if the course is not found,
    we should try going back in time one semester at a time."
    """
    all_srcdb = get_current_srcdb_codes()
    found_semesters = []

    for srcdb_info in all_srcdb[:8]:  # Check up to 8 semesters
        code = srcdb_info["code"]
        name = srcdb_info["name"]

        details = get_course_details(course_code, code)
        if not details:
            continue

        # Check if there are actual sections
        sections = details.get("allInGroup", [])
        if not sections and details.get("groupSize", 0) == 0:
            continue

        # Parse meeting times from the sections
        parsed_sections = []
        for sec in sections:
            parsed_sections.append({
                "crn": sec.get("crn", ""),
                "section_number": sec.get("no", ""),
                "schedule_type": sec.get("schd", ""),
                "status": sec.get("stat", ""),
                "is_cancelled": bool(sec.get("isCancelled")),
                "meets": sec.get("meets", ""),
                "instructor": sec.get("instr", "") or "TBA",
                "start_date": sec.get("start_date", ""),
                "end_date": sec.get("end_date", ""),
            })

        semester_data = {
            "semester_code": code,
            "semester_name": name,
            "code": details.get("code", course_code),
            "title": details.get("title", ""),
            "description": details.get("description", ""),
            "hours": details.get("hours_html", ""),
            "component": details.get("component", ""),
            "instructional_method": details.get("instructional_method", ""),
            "campus_location": details.get("campus_location", ""),
            "notes": details.get("clssnotes", ""),
            "registration_restrictions": details.get("registration_restrictions", ""),
            "status": details.get("status", ""),
            "dates": details.get("dates_html", ""),
            "section_count": len(parsed_sections),
            "sections": parsed_sections,
        }
        found_semesters.append(semester_data)

    result = {
        "course_code": course_code,
        "found": len(found_semesters) > 0,
        "semesters": found_semesters,
    }

    return result
