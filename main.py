from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field, EmailStr
from data import students

app = FastAPI()


class StudentCRUD(BaseModel):
    code: str = Field(..., min_length=3)
    name: str = Field(..., min_length=3)
    email: EmailStr
    age: int = Field(..., gt=0)


# ==========================
# GET ALL + SEARCH
# ==========================
@app.get("/students", tags=["Students"])
def get_students(
    keyword: str | None = Query(None),
    min_age: int | None = Query(None, gt=0),
    max_age: int | None = Query(None, gt=0),
):
    result = students

    if keyword:
        keyword = keyword.lower()
        result = [
            s for s in result
            if keyword in s["code"].lower()
            or keyword in s["name"].lower()
            or keyword in s["email"].lower()
        ]

    if min_age is not None:
        result = [s for s in result if s["age"] >= min_age]

    if max_age is not None:
        result = [s for s in result if s["age"] <= max_age]

    return {
        "message": "Successfully get students",
        "data": result
    }


# ==========================
# GET BY ID
# ==========================
@app.get("/students/{student_id}", tags=["Students"])
def get_student(student_id: int):

    for student in students:
        if student["id"] == student_id:
            return {
                "message": "Successfully get student",
                "data": student
            }

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )


# ==========================
# ADD
# ==========================
@app.post("/students", status_code=status.HTTP_201_CREATED, tags=["Students"])
def add_student(student: StudentCRUD):

    for s in students:
        if s["code"] == student.code:
            raise HTTPException(
                status_code=400,
                detail="Student code already exists"
            )

    new_student = {
        "id": len(students) + 1,
        "code": student.code,
        "name": student.name,
        "email": student.email,
        "age": student.age
    }

    students.append(new_student)

    return {
        "message": "Successfully add student",
        "data": new_student
    }


# ==========================
# UPDATE
# ==========================
@app.put("/students/{student_id}", tags=["Students"])
def update_student(student_id: int, student: StudentCRUD):

    for index, s in enumerate(students):

        if s["id"] == student_id:

            for other in students:
                if other["id"] != student_id and other["code"] == student.code:
                    raise HTTPException(
                        status_code=400,
                        detail="Student code already exists"
                    )

            students[index] = {
                "id": student_id,
                "code": student.code,
                "name": student.name,
                "email": student.email,
                "age": student.age
            }

            return {
                "message": "Successfully update student",
                "data": students[index]
            }

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )


# ==========================
# DELETE
# ==========================
@app.delete("/students/{student_id}", tags=["Students"])
def delete_student(student_id: int):

    for index, student in enumerate(students):

        if student["id"] == student_id:
            deleted = students.pop(index)

            return {
                "message": "Successfully delete student",
                "data": deleted
            }

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )