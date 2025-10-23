"""
Script to seed the database with sample data for demo purposes
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from src.core.database import SessionLocal, init_db
from src.models.database import Student, Topic, DifficultyLevel
import uuid


def seed_database():
    """Seed database with sample data"""
    print("Initializing database...")
    init_db()

    db = SessionLocal()

    try:
        # Check if data already exists
        existing_students = db.query(Student).count()
        if existing_students > 0:
            print(f"Database already has {existing_students} students. Skipping seed.")
            return

        print("Seeding sample students...")

        # Create sample students
        students = [
            Student(
                id=str(uuid.uuid4()),
                name="Alice Johnson",
                email="alice@example.com",
                preferred_difficulty=DifficultyLevel.BEGINNER
            ),
            Student(
                id=str(uuid.uuid4()),
                name="Bob Smith",
                email="bob@example.com",
                preferred_difficulty=DifficultyLevel.INTERMEDIATE
            ),
            Student(
                id=str(uuid.uuid4()),
                name="Charlie Brown",
                email="charlie@example.com",
                preferred_difficulty=DifficultyLevel.ADVANCED
            ),
        ]

        db.add_all(students)
        print(f"✓ Created {len(students)} students")

        # Create sample topics
        print("Seeding sample topics...")
        topics = [
            Topic(
                name="Python Basics",
                description="Introduction to Python programming language, syntax, and basic concepts",
                category="Programming"
            ),
            Topic(
                name="Data Structures",
                description="Arrays, Lists, Trees, Graphs, Hash Tables, and their implementations",
                category="Computer Science"
            ),
            Topic(
                name="Calculus",
                description="Derivatives, Integrals, Limits, and their applications",
                category="Mathematics"
            ),
            Topic(
                name="Machine Learning",
                description="Introduction to ML concepts, algorithms, and applications",
                category="Artificial Intelligence"
            ),
            Topic(
                name="Web Development",
                description="HTML, CSS, JavaScript basics and modern web frameworks",
                category="Programming"
            ),
            Topic(
                name="Database Design",
                description="Relational databases, normalization, SQL, and NoSQL concepts",
                category="Computer Science"
            ),
            Topic(
                name="Linear Algebra",
                description="Vectors, Matrices, Transformations, and their applications",
                category="Mathematics"
            ),
            Topic(
                name="Object-Oriented Programming",
                description="OOP principles: Encapsulation, Inheritance, Polymorphism, Abstraction",
                category="Programming"
            ),
        ]

        db.add_all(topics)
        print(f"✓ Created {len(topics)} topics")

        db.commit()
        print("\n✓ Database seeded successfully!")

        # Print summary
        print("\n" + "="*50)
        print("DEMO ACCOUNTS")
        print("="*50)
        for student in students:
            print(f"\nName: {student.name}")
            print(f"Email: {student.email}")
            print(f"ID: {student.id}")
            print(f"Level: {student.preferred_difficulty.value}")

        print("\n" + "="*50)
        print("AVAILABLE TOPICS")
        print("="*50)
        for topic in topics:
            print(f"- {topic.name} ({topic.category})")

        print("\n" + "="*50)

    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
