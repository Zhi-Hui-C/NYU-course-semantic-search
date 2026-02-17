"""
Scraper for NYU course bulletin.
Scrapes all courses from https://bulletins.nyu.edu/courses/
"""

import re
import time
import requests
from bs4 import BeautifulSoup
from sqlalchemy.orm import Session
from models import Course
from config import get_settings

settings = get_settings()


def get_department_links() -> list[dict]:
    """Get all department page links from the main courses page."""
    resp = requests.get(settings.NYU_BULLETIN_URL, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")

    seen = set()
    departments = []
    # The page lists departments as links under /courses/<dept>/
    for link in soup.select("a[href]"):
        href = link.get("href", "")
        if href.startswith("/courses/") and href != "/courses/" and href.endswith("/"):
            dept_code = href.strip("/").split("/")[-1].upper()
            if dept_code in seen:
                continue
            seen.add(dept_code)
            departments.append({
                "code": dept_code,
                "name": link.get_text(strip=True),
                "url": f"https://bulletins.nyu.edu{href}",
            })
    return departments


def scrape_department_courses(dept_url: str, dept_code: str) -> list[dict]:
    """Scrape all courses from a department page."""
    resp = requests.get(dept_url, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")

    courses = []
    for block in soup.select(".courseblock"):
        # Extract course code, title, and credits from structured spans
        code_el = block.select_one(".detail-code strong, .detail-code")
        title_el = block.select_one(".detail-title strong, .detail-title")
        credits_el = block.select_one(".detail-hours_html strong, .detail-hours_html")

        if not code_el:
            continue

        code = code_el.get_text(strip=True)
        name = title_el.get_text(strip=True) if title_el else ""
        
        # Extract credits from "(4 Credits)" format
        credits = ""
        if credits_el:
            credits_text = credits_el.get_text(strip=True)
            credits_match = re.search(r"(\d+(?:-\d+)?)\s*Credits?", credits_text, re.IGNORECASE)
            if credits_match:
                credits = credits_match.group(1)

        # Extract description from courseblockextra divs
        desc_parts = []
        for extra in block.select(".courseblockextra"):
            text = extra.get_text(strip=True)
            if text:
                desc_parts.append(text)
        description = " ".join(desc_parts)

        courses.append({
            "code": code,
            "name": name,
            "description": description,
            "department": dept_code,
            "credits": credits,
        })

    return courses


def scrape_all_courses(db: Session, progress_callback=None) -> dict:
    """Scrape all courses from all departments and store in DB."""
    departments = get_department_links()
    total_courses = 0
    total_departments = len(departments)
    errors = []

    for i, dept in enumerate(departments):
        try:
            courses = scrape_department_courses(dept["url"], dept["code"])

            for course_data in courses:
                existing = db.query(Course).filter(Course.code == course_data["code"]).first()
                if existing:
                    existing.name = course_data["name"]
                    existing.description = course_data["description"]
                    existing.department = course_data["department"]
                    existing.credits = course_data["credits"]
                else:
                    db.add(Course(**course_data))

            db.commit()
            total_courses += len(courses)

            if progress_callback:
                progress_callback(i + 1, total_departments, dept["code"], len(courses))

            # Be polite to the server
            time.sleep(0.3)

        except Exception as e:
            errors.append({"department": dept["code"], "error": str(e)})
            db.rollback()

    return {
        "total_departments": total_departments,
        "total_courses": total_courses,
        "errors": errors,
    }


def build_class_search_url(course_code: str, semester: str = "1264") -> str:
    """
    Build a URL for the NYU class search tool.
    Semester codes (srcdb): 1YYT where YY = last 2 digits of year,
      T = 2(January), 4(Spring), 6(Summer), 8(Fall)
    e.g., 1264 = Spring 2026, 1258 = Fall 2025, 1256 = Summer 2025
    """
    # Clean up course code: "CSCI-UA 101" -> subject=CSCI-UA, catalog_nbr=101
    parts = course_code.rsplit(" ", 1)
    if len(parts) == 2:
        subject = parts[0].strip()
        catalog_nbr = parts[1].strip()
    else:
        subject = course_code
        catalog_nbr = ""

    base = settings.NYU_CLASS_SEARCH_URL
    url = f"{base}?p_term={semester}&p_subject={subject}"
    if catalog_nbr:
        url += f"&p_catalog_nbr={catalog_nbr}"
    return url


def get_semester_codes(year: int = 2026) -> list[str]:
    """
    Generate semester codes for a given year and nearby semesters, most recent first.
    Format: 1YYT where T = 2(January), 4(Spring), 6(Summer), 8(Fall)
    """
    yy = year % 100
    prefix = f"1{yy}"
    codes = [
        f"{prefix}8",  # Fall
        f"{prefix}6",  # Summer
        f"{prefix}4",  # Spring
        f"{prefix}2",  # January
    ]
    # Also include previous year
    prev_yy = (year - 1) % 100
    prev_prefix = f"1{prev_yy}"
    codes.extend([
        f"{prev_prefix}8",  # Previous Fall
        f"{prev_prefix}6",  # Previous Summer
        f"{prev_prefix}4",  # Previous Spring
        f"{prev_prefix}2",  # Previous January
    ])
    return codes
