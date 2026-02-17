"""
Pydantic schemas for request/response models.
"""

from pydantic import BaseModel, EmailStr
from datetime import datetime


# --- Auth ---
class UserCreate(BaseModel):
    username: str
    email: str
    password: str


class UserLogin(BaseModel):
    username: str
    password: str


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# --- Course ---
class CourseOut(BaseModel):
    id: int
    code: str
    name: str
    description: str
    department: str
    credits: str
    embedded: bool

    class Config:
        from_attributes = True


class SearchQuery(BaseModel):
    query: str
    n_results: int = 20


class SearchResult(BaseModel):
    id: int
    code: str
    name: str
    department: str
    credits: str
    description: str
    distance: float
    class_search_urls: list[str] = []
    is_saved: bool = False
    is_voted: bool = False


class SearchResponse(BaseModel):
    query: str
    results: list[SearchResult]


# --- Saved Courses ---
class SaveCourseRequest(BaseModel):
    course_id: int
    notes: str = ""


class SavedCourseOut(BaseModel):
    id: int
    course: CourseOut
    notes: str
    created_at: datetime

    class Config:
        from_attributes = True


# --- Votes ---
class VoteRequest(BaseModel):
    course_id: int
    query: str


class VoteOut(BaseModel):
    id: int
    course_id: int
    query: str
    value: int


# --- Class Search Details ---
class SectionInfo(BaseModel):
    crn: str
    section_number: str
    schedule_type: str
    status: str
    is_cancelled: bool = False
    meets: str
    instructor: str
    start_date: str
    end_date: str


class SemesterDetail(BaseModel):
    semester_code: str
    semester_name: str
    code: str
    title: str
    description: str
    hours: str
    component: str
    instructional_method: str
    campus_location: str
    notes: str
    registration_restrictions: str
    status: str
    dates: str
    section_count: int
    sections: list[SectionInfo]


class CourseDetailResponse(BaseModel):
    course_code: str
    found: bool
    semesters: list[SemesterDetail]


# --- Scrape / Embed status ---
class TaskStatus(BaseModel):
    status: str
    message: str
    details: dict = {}
