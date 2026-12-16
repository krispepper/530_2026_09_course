"""
purpose: lists of constants used with application

creator: Carrie
created: 11.13.26

modifiers: Carrie
last modified: 11.30.26
"""
import enum


class ROLE(enum.Enum):
    """User roles."""
    student = "stu"
    instructor = "ins"
    deptChair = "dc"
    schoolAdmin = "sca"

class standardQuestions(enum.Enum):
    """Standard questions for evaluation form."""
    Q1 = 1, "The instructor presents the subject matter in a clear and understandable way."
    Q2 = 2, "The instructor uses class time effectively and efficiently."
    Q3 = 3, "The instructor creates an atmosphere that encourages questions and discussion."
    Q4 = 4, "The instructor treats students with respect."
    Q5 = 5, "Exams and assignments are well connected to course objectives."
    Q6 = 6, "Assigned materials are relevant to class."
    Q7 = 7, "I would recommend this course to other students."
    Q8 = 8, "This course has improved my critical thinking skills."
    Q9 = 9, "What did you like most about this course?"
    Q10 = 10, "What suggestions do you have for improving this course?"
