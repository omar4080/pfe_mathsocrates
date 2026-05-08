from .database import init_db, SessionLocal
from .models import Teacher, Student, TeacherStudent

def seed():
    """Insère des données de test pour vérifier que tout fonctionne."""
    db = SessionLocal()

    # Enseignant (idempotent)
    teacher = db.query(Teacher).filter(Teacher.email == "alaoui@school.ma").one_or_none()
    if teacher is None:
        teacher = Teacher(name="Prof. Alaoui", email="alaoui@school.ma")
        db.add(teacher)
        db.commit()
        db.refresh(teacher)

    # Élève (idempotent)
    student = db.query(Student).filter(Student.email == "youssef@school.ma").one_or_none()
    if student is None:
        student = Student(name="Youssef", email="youssef@school.ma", profile="normal")
        db.add(student)
        db.commit()
        db.refresh(student)

    # Lien enseignant ↔ élève
    link = (
        db.query(TeacherStudent)
        .filter(TeacherStudent.teacher_id == teacher.id, TeacherStudent.student_id == student.id)
        .one_or_none()
    )
    if link is None:
        link = TeacherStudent(teacher_id=teacher.id, student_id=student.id)
        db.add(link)
        db.commit()

    print(f"Enseignant créé : {teacher.name} (id={teacher.id})")
    print(f"Élève créé      : {student.name} (id={student.id})")
    db.close()

if __name__ == "__main__":
    init_db()   # crée les tables
    seed()      # insère des données de test