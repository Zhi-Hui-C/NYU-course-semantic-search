"""
API routes for authentication, search, saved courses, and voting.
"""

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from database import get_db
from models import Course, User, SavedCourse, Vote
from schemas import (
    UserCreate, UserOut, Token,
    SearchQuery, SearchResponse, SearchResult,
    SaveCourseRequest, SavedCourseOut,
    VoteRequest, VoteOut,
    CourseOut, TaskStatus,
    CourseDetailResponse,
)
from auth import hash_password, verify_password, create_access_token, get_current_user, get_optional_user
from scraper import scrape_all_courses, build_class_search_url, get_semester_codes
from vector_store import search_courses, embed_all_courses
from class_search import fetch_course_details_multi_semester

router = APIRouter(prefix="/api")

# ────────────────────────────── Auth ──────────────────────────────


@router.post("/auth/register", response_model=Token)
def register(body: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.username == body.username).first():
        raise HTTPException(status_code=400, detail="Username already taken")
    if db.query(User).filter(User.email == body.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        username=body.username,
        email=body.email,
        hashed_password=hash_password(body.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token({"sub": user.username})
    return Token(
        access_token=token,
        user=UserOut.model_validate(user),
    )


@router.post("/auth/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form.username).first()
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": user.username})
    return Token(
        access_token=token,
        user=UserOut.model_validate(user),
    )


@router.get("/auth/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user


# ────────────────────────────── Scrape & Embed ──────────────────────────────

scrape_status = {"running": False, "result": None}
embed_status = {"running": False, "result": None}


def _run_scrape(db_session_factory):
    from database import SessionLocal
    db = SessionLocal()
    try:
        scrape_status["running"] = True
        scrape_status["result"] = None
        result = scrape_all_courses(db)
        scrape_status["result"] = result
    except Exception as e:
        scrape_status["result"] = {"error": str(e)}
    finally:
        scrape_status["running"] = False
        db.close()


def _run_embed(db_session_factory):
    from database import SessionLocal
    db = SessionLocal()
    try:
        embed_status["running"] = True
        embed_status["result"] = None
        result = embed_all_courses(db)
        embed_status["result"] = result
    except Exception as e:
        embed_status["result"] = {"error": str(e)}
    finally:
        embed_status["running"] = False
        db.close()


@router.post("/scrape", response_model=TaskStatus)
def trigger_scrape(background_tasks: BackgroundTasks):
    if scrape_status["running"]:
        return TaskStatus(status="running", message="Scrape already in progress")
    background_tasks.add_task(_run_scrape, None)
    return TaskStatus(status="started", message="Course scraping started in background")


@router.get("/scrape/status", response_model=TaskStatus)
def get_scrape_status():
    if scrape_status["running"]:
        return TaskStatus(status="running", message="Scrape in progress")
    if scrape_status["result"] is None:
        return TaskStatus(status="idle", message="No scrape has been run yet")
    return TaskStatus(
        status="completed",
        message="Scrape completed",
        details=scrape_status["result"],
    )


@router.post("/embed", response_model=TaskStatus)
def trigger_embed(background_tasks: BackgroundTasks):
    if embed_status["running"]:
        return TaskStatus(status="running", message="Embedding already in progress")
    background_tasks.add_task(_run_embed, None)
    return TaskStatus(status="started", message="Embedding started in background")


@router.get("/embed/status", response_model=TaskStatus)
def get_embed_status():
    if embed_status["running"]:
        return TaskStatus(status="running", message="Embedding in progress")
    if embed_status["result"] is None:
        return TaskStatus(status="idle", message="No embedding has been run yet")
    return TaskStatus(
        status="completed",
        message="Embedding completed",
        details=embed_status["result"],
    )


# ────────────────────────────── Search ──────────────────────────────


@router.post("/search", response_model=SearchResponse)
def search(
    body: SearchQuery,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
):
    raw_results = search_courses(body.query, n_results=body.n_results)

    # Enrich with DB data
    results = []
    for r in raw_results:
        course = db.query(Course).filter(Course.id == r["id"]).first()
        if not course:
            continue

        # Build class search URLs for multiple semesters
        semester_codes = get_semester_codes()
        class_search_urls = [
            build_class_search_url(course.code, sem) for sem in semester_codes[:4]
        ]

        is_saved = False
        is_voted = False
        if user:
            is_saved = (
                db.query(SavedCourse)
                .filter(SavedCourse.user_id == user.id, SavedCourse.course_id == course.id)
                .first()
                is not None
            )
            is_voted = (
                db.query(Vote)
                .filter(Vote.user_id == user.id, Vote.course_id == course.id, Vote.query == body.query)
                .first()
                is not None
            )

        results.append(
            SearchResult(
                id=course.id,
                code=course.code,
                name=course.name,
                department=course.department,
                credits=course.credits,
                description=course.description or "",
                distance=r["distance"],
                class_search_urls=class_search_urls,
                is_saved=is_saved,
                is_voted=is_voted,
            )
        )

    return SearchResponse(query=body.query, results=results)


# ────────────────────────────── Courses ──────────────────────────────


@router.get("/courses", response_model=list[CourseOut])
def list_courses(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    return db.query(Course).offset(skip).limit(limit).all()


@router.get("/courses/count")
def count_courses(db: Session = Depends(get_db)):
    total = db.query(Course).count()
    embedded = db.query(Course).filter(Course.embedded == True).count()
    return {"total": total, "embedded": embedded}


@router.get("/courses/{course_id}", response_model=CourseOut)
def get_course(course_id: int, db: Session = Depends(get_db)):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course


@router.get("/courses/{course_id}/details", response_model=CourseDetailResponse)
def get_course_details(course_id: int, db: Session = Depends(get_db)):
    """
    Fetch real-time course details from NYU class search API.
    Tries multiple semesters to find when the course is offered.
    """
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    result = fetch_course_details_multi_semester(course.code)
    return result


# ────────────────────────────── Saved Courses ──────────────────────────────


@router.get("/saved", response_model=list[SavedCourseOut])
def list_saved(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return (
        db.query(SavedCourse)
        .filter(SavedCourse.user_id == user.id)
        .order_by(SavedCourse.created_at.desc())
        .all()
    )


@router.post("/saved", response_model=SavedCourseOut)
def save_course(
    body: SaveCourseRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    course = db.query(Course).filter(Course.id == body.course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    existing = (
        db.query(SavedCourse)
        .filter(SavedCourse.user_id == user.id, SavedCourse.course_id == body.course_id)
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="Course already saved")

    saved = SavedCourse(user_id=user.id, course_id=body.course_id, notes=body.notes)
    db.add(saved)
    db.commit()
    db.refresh(saved)
    return saved


@router.delete("/saved/{course_id}")
def unsave_course(
    course_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    saved = (
        db.query(SavedCourse)
        .filter(SavedCourse.user_id == user.id, SavedCourse.course_id == course_id)
        .first()
    )
    if not saved:
        raise HTTPException(status_code=404, detail="Saved course not found")
    db.delete(saved)
    db.commit()
    return {"detail": "Course removed from saved list"}


# ────────────────────────────── Votes ──────────────────────────────


@router.post("/vote", response_model=VoteOut)
def vote_course(
    body: VoteRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    course = db.query(Course).filter(Course.id == body.course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    existing = (
        db.query(Vote)
        .filter(
            Vote.user_id == user.id,
            Vote.course_id == body.course_id,
            Vote.query == body.query,
        )
        .first()
    )
    if existing:
        # Toggle: remove vote
        db.delete(existing)
        db.commit()
        return VoteOut(
            id=0, course_id=body.course_id, query=body.query, value=0,
        )

    vote = Vote(user_id=user.id, course_id=body.course_id, query=body.query)
    db.add(vote)
    db.commit()
    db.refresh(vote)
    return vote


@router.get("/votes", response_model=list[VoteOut])
def list_votes(
    query: str | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(Vote).filter(Vote.user_id == user.id)
    if query:
        q = q.filter(Vote.query == query)
    return q.order_by(Vote.created_at.desc()).all()
