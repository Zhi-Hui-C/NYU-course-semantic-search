"""
CLI script to scrape all NYU courses and generate embeddings.
Run once to populate the database:

    python setup_courses.py
"""

import os
import sys

# Ensure working directory is the backend folder (so DB files are found)
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import engine, Base, SessionLocal
from models import Course
from scraper import scrape_all_courses
from vector_store import embed_all_courses

# Create tables
Base.metadata.create_all(bind=engine)


def main():
    db = SessionLocal()

    # Step 1: Scrape (skip if courses already exist)
    existing = db.query(Course).count()
    if existing > 0:
        print(f"Skipping scrape — {existing} courses already in database.")
        print("  (Delete nyu_courses.db to re-scrape)")
    else:
        print("=" * 50)
        print("Step 1: Scraping courses from NYU bulletin...")
        print("=" * 50)

        def scrape_progress(done, total, dept, count):
            print(f"  [{done}/{total}] {dept}: {count} courses")

        result = scrape_all_courses(db, progress_callback=scrape_progress)
        print(f"\nScraping complete: {result['total_courses']} courses from {result['total_departments']} departments")
        if result["errors"]:
            print(f"  {len(result['errors'])} errors:")
            for e in result["errors"]:
                print(f"    - {e['department']}: {e['error']}")

    # Step 2: Embed
    print("\n" + "=" * 50)
    print("Step 2: Generating embeddings (this may take a while on first run)...")
    print("=" * 50)

    def embed_progress(done, total):
        print(f"  Embedded {done}/{total} courses")

    result = embed_all_courses(db, progress_callback=embed_progress)
    print(f"\nEmbedding complete: {result['embedded']}/{result['total']} courses embedded")

    db.close()
    print("\nDone! You can now start the server with: uvicorn main:app --reload")


if __name__ == "__main__":
    main()
