"""
File: 
    database.py 
Purpose: 
    This file contains functions that interact with the database in some way.
    Includes functions that query the database using SELECT, INSERT, UPDATE, and DELETE.
    Functions are used in export.py and app.py.

Creator: 
    Carrie 
Creation Date: 
    November 8th, 2026

Modifiers: 
    Carrie, Faith, Hugo, Ryan
Last Modification Date: 
    December 15th, 2026
"""

import os

import mysql.connector
from dotenv import load_dotenv

from constants import ROLE

# env variables
load_dotenv()
USER = os.getenv("USER")
DB = os.getenv("DB")

# Database
def getDB():
    """Connects to the db or if connection is unsuccessful prints error message."""
    try:
        db = mysql.connector.connect(
            host="localhost",
            user=USER,
            database=DB,
        )

        return db
    except Exception as e:
        return f"Database connections failed: {e}"

# USER FUNCTIONS

# Gets firstName, lastName, & userID from the user table.
def getUsersInfo() -> str:
    # establish DB connection & define cursor
    userDB = getDB()
    usercursor = userDB.cursor(dictionary=True)

    query = "SELECT firstName, lastName, userID FROM user;"

    usercursor.execute(query)
    DBresult_array = usercursor.fetchall() # get all the data

    # close everything
    usercursor.close() 
    userDB.close()

    return DBresult_array # array of JSON

# Gets firstName & lastName from user table given a specified userID
def getUserNameFromId(userID) -> str:

    # establish DB connection
    userDB = getDB()
    usercursor = userDB.cursor(dictionary=True)

    query = 'select firstName, lastName from user where userID = %s;'
    usercursor.execute(query, (userID,))
    DBresult_dict = usercursor.fetchone()

    # close DB and cursor
    usercursor.close() 
    userDB.close()

    # ensure the user was actually found
    if DBresult_dict is not None:
        return DBresult_dict
    else:
        # return error message
        return f"User not found with userID of: '{userID}'."

def getUserRole(userID: str) -> str:
    """ 
    Given a user ID returns the role (instructor, student, department chair or school admin).

    args: 
        userID (str): ID of user
    return: 
        role (str): returns one of these ('stu', 'ins', 'sca', 'dc')
            stu = student
            ins = instructor
            sca = school administrator
            dc = department chair
    """
    # open database connection
    userDB = getDB()
    # cursor fetch will return as dict
    usercursor = userDB.cursor(dictionary=True)

    # query for db
    query = "SELECT role FROM user WHERE userID = %s"
    # run query using instructorID
    usercursor.execute(query, (userID,))
    # get results as dict
    DBresult_dict = usercursor.fetchone()

    # check user was found
    if DBresult_dict is not None:
        # get list of section IDs
        role = DBresult_dict["role"]

        # close DB and cursor
        usercursor.close() 
        userDB.close()

        # return role
        return role
    else:
        # close DB and cursor
        usercursor.close() 
        userDB.close()

        # return error message
        return f"No role found for userID '{userID}'."

def getRoleID(userID: str) -> str:
    """ 
    Given a user ID returns the role specific ID.

    args: 
        userID (str): ID of user
    return: 
        roleID (str): ID related to user's specific role (instructorID, adminID, studentID)
    """
    # get user role
    role = getUserRole(userID)

    # set table and id name for query 
    # or return error message if not one of the set four
    if role == ROLE.student.value:
        table = 'student'
        id = 'studentID'
    elif role == ROLE.instructor.value:
        table = 'instructor'
        id = 'instructorID'
    elif role == ROLE.schoolAdmin.value:
        table = 'schoolAdmin'
        id = 'adminID'
    elif role == ROLE.deptChair.value:
        table = 'instructor'
        id = 'instructorID'
    else: 
        # will return if no role is found
        return f"No specialized role ID for userID '{userID}'."
    
    # open database connection
    userDB = getDB()
    # cursor fetch will return as dict
    usercursor = userDB.cursor(dictionary=True)

    # query for db
    query = f"SELECT {id} FROM {table} WHERE userID = %s"
    # run query using userID
    usercursor.execute(query, (userID,))
    # get results as dict
    DBresult_dict = usercursor.fetchone()

    if DBresult_dict is not None:
        # get instructorID
        roleID = DBresult_dict[id]
    
        # close DB and cursor
        usercursor.close() 
        userDB.close()

        # return role specific ID
        return roleID
    else:
        # close DB and cursor
        usercursor.close() 
        userDB.close()

        # return error message
        return f"{userID} NOT FOUND in {table} table."

def getDept(userID: str) -> int:
    """
    Function returns a dict with evaluation responses associated with a given department chair.
        
    argss: 
        userID (str): id of instructor (or department chair)
    return: 
        dept (int): dept id for a given instructor.
    """
    # open database connection
    userDB = getDB()
    # cursor fetch will return as dict
    usercursor = userDB.cursor(dictionary=True)

    # query for db
    query = "SELECT deptID FROM instructor WHERE userID = %s"
    # run query using instructorID
    usercursor.execute(query, (userID,))
    # get results as dict
    DBresult_dict = usercursor.fetchone()

    # check user was found
    if DBresult_dict is not None:
        # get list of section IDs
        dept = DBresult_dict["deptID"]

        # close DB and cursor
        usercursor.close() 
        userDB.close()

        # return role
        return dept
    else:
        # close DB and cursor
        usercursor.close() 
        userDB.close()

        # return error message
        return f"No dept found for userID '{userID}'."

def getRoster(secID: int, courseID: int, term: str) -> list[dict]:
    """
    Function returns a dict with students attending a given class.
        
    argss: 
        secID (int): id of section for class
        courseID (int): id of course for class
        term (int): term for class (format: F or S followed by last two digits of year ex: F26)
    return: 
        roster (list[dict]): list of students in a class.
    """
    # open database connection
    userDB = getDB()
    # cursor fetch will return as dict
    usercursor = userDB.cursor(dictionary=True)

    # query to get list of student information for a specific class
    query = (
        "WITH enrollStudents AS ("
            "SELECT u.userID, u.firstName, u.lastName, u.email, e.enrollID, e.status AS enrollmentStatus, e.removed_at "
            "FROM user AS u "
            "JOIN enrollment AS e "
            "ON e.studentID = u.userID "
            "WHERE e.secID = %s "
            "AND e.courseID = %s AND e.term = %s" \
        ") SELECT s.userID, s.studentID, es.firstName, es.lastName, es.email,  es.enrollmentStatus, es.removed_at,"
        " IFNULL(ev.status, 'Not Started') AS status "
        "FROM enrollStudents AS es "
        "JOIN student AS s "
        "ON es.userID = s.userID "
        "LEFT JOIN evaluationStatus AS ev "
        "ON es.enrollID = ev.enrollID;"
        )
    # run query
    usercursor.execute(query, (secID, courseID, term))
    # get results as dict
    DBresult_dict = usercursor.fetchall()

    # check if any students were found
    if all(student == {} for student in DBresult_dict):

        # close DB and cursor
        usercursor.close() 
        userDB.close()
        

        # return error message
        return f"No enrollment found for course '{courseID}-{secID}-{term}'."

    # close DB and cursor
    usercursor.close() 
    userDB.close()

    # return role
    return DBresult_dict

def canViewRoster(courseID: int, secID: int, term: str) -> tuple:
    """
    Function returns a list with the userIDs of the class instructor and dept chair
        
    args: 
        secID (int): id of section for class
        courseID (int): id of course for class
        term (int): term for class (format: F or S followed by last two digits of year ex: F26)
    return: 
        allowedAccess(tuple): list of userID of instructor of course and dept chair 
    """
    # open database connection
    userDB = getDB()
    # cursor fetch will return as dict
    usercursor = userDB.cursor()

    # query for instructor and dept chair related to a class
    query = (
        "WITH courseSec AS ("
        "SELECT s.instructorID, s.courseID, s.secID, s.term, c.deptID "
        "FROM sections AS s "
        "JOIN courses AS c "
        "ON c.courseID = s.courseID" 
        ") "
        "SELECT d.chair, cs.instructorID "
        "FROM courseSec AS cs "
        "JOIN dept AS d "
        "ON d.ID = cs.deptID "
        "WHERE cs.courseID = %s " 
        "AND cs.secID = %s " 
        "AND cs.term = %s"
    )
    # run query using userID
    usercursor.execute(query, (courseID, secID, term))

    # get results as dict
    allowedAccess_DB= usercursor.fetchone()

    # check if none returned
    if not allowedAccess_DB:
        # return empty list if no instructors found
        return []

    # tuple of instructor and dept chair userIDs what can view roster
    return allowedAccess_DB

def getInstructorByCourse(courseID: int, secID: int, term: str) -> str:
    """
    Function returns userID of an instructor for a given class
       
    argss: 
        secID (int): id of section for class
        courseID (int): id of course for class
        term (int): term for class (format: F or S followed by last two digits of year ex: F26)
    return: 
        userID (str): userID for instructor teaching class
    """
    # open database connection
    userDB = getDB()
    # cursor fetch will return as dict
    usercursor = userDB.cursor(dictionary=True)

    # query for db
    query = (
        "SELECT instructorID "
        "FROM sections "
        "WHERE courseID=%s AND secID=%s AND term=%s" 
    )
    # run query using instructorID
    usercursor.execute(query, (courseID, secID, term))
    # get results as dict
    instructorInfo = usercursor.fetchone()

    # close DB and cursor
    usercursor.close() 
    userDB.close()

    # check user was found
    if instructorInfo and instructorInfo["instructorID"] != None: 
        # return instructor info
        userID = instructorInfo["instructorID"]
        return userID
    else:
        # return error message 
        return f"No instructor found for {courseID}-{secID}-{term}."

# EVALUATION FUNCTIONS
def getEvalListInstructor(instructorID: str) -> list[dict]:
    """ 
    Function returns a dict with evaluation responses associated with a given instructor.
    
    argss: 
        instructorID (str): id of instructor
    return: 
        evalResponses (dict): a dict of evaluation responses associated with a given instructor

    """
    # open database connection
    evalDB = getDB()
    # cursor fetch will return as dictionary
    evalcursor = evalDB.cursor(dictionary=True)

    # query for getting evalIDs
    queryEvalIDs = (
        "SELECT evalID "
        "FROM sections AS s "
        "JOIN evaluation AS e "
            "ON s.courseID = e.courseID "
            "AND s.secID = e.secID " 
            "AND s.term = e.term "
        "WHERE instructorID = %s"
        )
    # run query using instructorID
    evalcursor.execute(queryEvalIDs, (instructorID,))
    # get results from query as list 
    evalIDs_list = [eval['evalID'] for eval in evalcursor.fetchall()]

    # check if no evalIDs were found
    if not evalIDs_list:
        return "No evaluation responses found."

    # make placeholders
    placeholders = ", ".join(["%s"]*len(evalIDs_list))

    # query for getting evaluation responses
    queryResponses = (
        "SELECT er.evalResponseID, "
            "er.studentID, "
            "er.response, "
            "er.created_at, "
            "er.last_modified, "
            "er.enrollID, "
            "er.fieldID, "
            "er.evalID, "
            "e.anon, " 
            "c.name "
        "FROM evalResponse AS er " 
        "JOIN evaluation AS e "
            "ON er.evalID = e.evalID "
        "JOIN courses AS c " 
            "ON e.courseID = c.courseID "
        f"WHERE er.evalID IN ({placeholders}) "
        "ORDER BY er.evalID"
    )
    # run query using evalIDs
    evalcursor.execute(queryResponses, tuple(evalIDs_list))

    # get results from query
    evalResponses = evalcursor.fetchall()

    # close DB and cursor
    evalcursor.close() 
    evalDB.close()

    # if empty return error message
    if all(evalResponse == {} for evalResponse in evalResponses):
        return "No evaluation responses found."
    
    # return eval responses
    return evalResponses


# Retrieves stuent responses associated with the dept 
def getEvalListDeptChair(deptChairID: str) -> list[dict]:
    """ 
    Function returns a dict with evaluation responses associated with a given department chair.
    
    args: 
        deptChairID (str): id of department chair
    return: 
        evalResponses (dict): a dict of evaluation responses associated with a given dept chair.
    """

    # get dept for deptChair
    dept = getDept(deptChairID)

    # open database connection
    evalDB = getDB() 
    # cursor fetch will return as dictionary
    evalcursor = evalDB.cursor(dictionary=True)

    # query for getting evalIDs
    queryEvalIDs = (
            "WITH instructorEval (instructorID, evalID) AS ("
            "SELECT s.instructorID, e.evalID "
            "FROM sections AS s "
            "JOIN evaluation AS e "
            "ON s.courseID = e.courseID "
            "AND s.secID = e.secID "
            "AND s.term = e.term),"

            "evalDept AS ("
            "SELECT e.evalID, i.deptID "
            "from instructor as i "
            "JOIN instructorEval as e "
            "ON i.userID = e.instructorID) "

            "SELECT evalID "
            "FROM evalDept "
            "WHERE deptID = %s;"
        )
    
    # run query using instructorID
    evalcursor.execute(queryEvalIDs, (dept,))
    # get results from query as list 
    evalIDs_list = [eval['evalID'] for eval in evalcursor.fetchall()]

    # check if no evalIDs were found
    if not evalIDs_list:
        # note that Faith had :         evalcursor.close();  evalDB.close() here
        return "No evaluation responses found."

    # make placeholders
    placeholders = ", ".join(["%s"]*len(evalIDs_list))

    # query for getting evaluation responses
    queryResponses = (
        "SELECT evalResponseID, "
                "studentID, "
                "response, "
                "created_at, "
                "last_modified, "
                "enrollID, "
                "fieldID, "
                "evalID "
        "FROM evalResponse "
        f"WHERE evalID IN ({placeholders}) "
        "ORDER BY evalID"
    )
    # run query using evalIDs
    evalcursor.execute(queryResponses, tuple(evalIDs_list))
    # get results from query
    evalResponses = evalcursor.fetchall()

    evalcursor.close()
    evalDB.close()

    # if empty return error message
    if all(evalResponse == {} for evalResponse in evalResponses):
            return "No evaluation responses found."

    # else return eval responses
    return evalResponses

# Retrieves all evaluations associated with the dept (even without responses)
def getDepartmentEvaluations(deptChairID):
    """ 
        Returns all the evaluations associated with the department chair's respective department. 
        Includes evals that haven't been filled out 
    """

    dept = getDept(deptChairID)

    evalDB = getDB()
    evalcursor = evalDB.cursor(dictionary=True)

    # Retrive evals that belong to that department 
    query = (
        "SELECT e.* FROM evaluation AS e "
        "JOIN courses AS c ON e.courseID = c.courseID "
        "WHERE c.deptID = %s ORDER BY e.evalID"
    )

    evalcursor.execute(query, (dept,) )
    evaluations = evalcursor.fetchall()

    evalcursor.close()
    evalDB.close()

    if not evaluations:
        return "No evaluations found"

    return evaluations

def getEvalByClass(courseID: int, secID: int, term: str) -> list[dict]:
    """ 
    Function returns a dict with evaluation responses associated with a given class.
    
    argss: 
        secID (int): id of section for class
        courseID (int): id of course for class
        term (int): term for class (format: F or S followed by last two digits of year ex: F26)
    return: 
        a dict of evaluation responses associated with a class.
    """
    # open database connection
    evalDB = getDB()
    # cursor fetch will return as dictionary
    evalcursor = evalDB.cursor(dictionary=True)

    # query for getting evalIDs 
    queryEvalIDs = (
         "WITH evals AS ("
         "SELECT e.*, f.title, f.fieldSubject "
         "FROM evalResponse AS e "
         "JOIN formField AS f "
         "ON e.evalID = f.evalID "
         "AND e.fieldID = f.fieldID), "
         "evalCourse AS ("
         "SELECT ev.*, e.courseID, e.secID, e.term "
         "FROM evals AS ev "
         "JOIN evaluation AS e "
         "ON ev.evalID = e.evalID " 
         "WHERE courseID = %s AND secID = %s AND term = %s) "
         "SELECT * from evalCourse" 
        )
    # run query using instructorID
    evalcursor.execute(queryEvalIDs, (courseID, secID, term))
    # get results from query as list 
    evalResponses = evalcursor.fetchall()

    # close DB and cursor
    evalcursor.close() 
    evalDB.close()

    # if empty return error message
    if all(evalResponse == {} for evalResponse in evalResponses):
         return f"No evaluation responses found for {courseID}-{secID}-{term}."

    # else return eval responses
    return evalResponses

def getClassEval(courseID: int, secID: int, term: str) -> list[dict]:
    """ 
    Function returns a dict of evaluation form information for a given class.
    
    argss: 
        secID (int): id of section for class
        courseID (int): id of course for class
        term (int): term for class (format: F or S followed by last two digits of year ex: F26)
    return: 
        a dict of evaluation information
    """
    # open database connection
    evalDB = getDB()
    # cursor fetch will return as dictionary
    evalcursor = evalDB.cursor(dictionary=True)

    # query for getting evalIDs 
    queryEvalIDs = (
         "SELECT evalID, "
            "creator, "
            "secID, "
            "courseID, "
            "term, "
            "customName, "
            "deadline "
         "FROM evaluation "
         "WHERE courseID = %s "
         "AND secID = %s AND term = %s"
        )
    # run query using instructorID
    evalcursor.execute(queryEvalIDs, (courseID, secID, term))
    # get results from query as list 
    evalInfo = evalcursor.fetchall()

    # close DB and cursor
    evalcursor.close() 
    evalDB.close()

    # if empty return error message
    if all(info == {} for info in evalInfo):
         return f"No evaluation found for {courseID}-{secID}-{term}."

    # else return eval information
    return evalInfo

def getSpecEval(evalID: str, studentID: str) -> list[dict]:
    """ 
    Returns eval response of based on evalID.

    argss: 
        evalID (str): id of evaluation
    return: 
        evalResponses (dict): a dict of evaluation responses of a given evaluation.
    """ 

    # open database connection
    evalDB = getDB()
    # cursor fetch will return as dict
    evalcursor = evalDB.cursor(dictionary=True)

    # query for db
    query = (
        "SELECT "
            "f.fieldID, "
            "f.title, "
            "er.response, "
            "er.created_at, "
            "er.last_modified, "
            "e.courseID "
        "FROM evalResponse AS er "
        "JOIN formField AS f "
        "ON er.evalID = f.evalID "
        "AND er.fieldID = f.fieldID "
        "JOIN evaluation AS e "
        "ON er.evalID = e.evalID "
        "WHERE er.studentID = %s " 
        "AND er.evalID = %s "
        "ORDER BY fieldID"
    )
    # run query using section IDs
    evalcursor.execute(query, (studentID, evalID,))
    # get results as dict
    evalResponses = evalcursor.fetchall()

    # close DB and cursor
    evalcursor.close() 
    evalDB.close()
    
    # if empty return error message
    if all(evalResponse == {} for evalResponse in evalResponses):
            return "No evaluation responses found."

    # else return eval responses
    return evalResponses

# COURSE FUNCTIONS
def getCourseName(courseID: int) -> str:
    """
    Function returns a information about an given class
       
    argss: 
        courseID (int): id of course for class
    return: 
        courseName (str): name of course
    """
    # open database connection
    courseDB = getDB()
    # cursor fetch will return as dict
    coursecursor = courseDB.cursor(dictionary=True)

    # query for db
    query = (
        "SELECT name "
        "FROM courses "
        "WHERE courseID=%s" 
    )
    # run query 
    coursecursor.execute(query, (courseID,))
    # get results as dict
    DBresult_dict = coursecursor.fetchone()

    # close DB and cursor
    coursecursor.close() 
    courseDB.close()

    # check course was found
    if DBresult_dict: 
        # return course name
        courseName = DBresult_dict["name"]
        return courseName
    else:
        # return error message 
        return f"No course name found for {courseID}."

def getCourseDept(courseID: int) -> str:
    """
    Function returns a course's department
        
    argss: 
        courseID (int): id of course for class
    return: 
        dept (str): name of dept
    """
    # open database connection
    courseDB = getDB()
    # cursor fetch will return as dict
    coursecursor = courseDB.cursor(dictionary=True)

    # query for db
    query = (
        "SELECT code "
        "FROM dept AS d "
        "JOIN courses AS c "
        "ON c.deptID = d.ID "
        "WHERE c.courseID=%s" 
    )
    # run query using courseID
    coursecursor.execute(query, (courseID, ))
    # get results as dict
    DBresult_dict = coursecursor.fetchone()

    # close DB and cursor
    coursecursor.close() 
    courseDB.close()

    # check course dept was found
    if DBresult_dict: 
        # return course dept code
        dept = DBresult_dict["code"]
        return dept
    else:
        # return error message 
        return f"No dept id for course {courseID}."

def getCourseListStudent(userID: str) -> list[dict]:
    """
    Function returns a list of course information for a given student.
        
    argss: 
        userID (str): id of user
    return: 
        courses (list[dict]): course information (name, course, sec, term) for courses of a student 
    """
    
    # get user name
    userName = getUserNameFromId(userID)

    # open database connection
    courseDB = getDB()
    # cursor fetch will return as dict
    coursecursor = courseDB.cursor(dictionary=True)

    # query for db
    query = (
        "WITH courseInfo AS ("
        "SELECT c.name, s.courseID, s.secID, s.term "
        "FROM courses as c "
        "JOIN sections as s "
        "ON c.courseID = s.courseID) "
        "SELECT ci.* "
        "FROM courseInfo AS ci "
        "JOIN enrollment AS e "
        "ON ci.courseID = e.courseID "
        "AND ci.secID = e.secID "
        "AND ci.term = e.term "
        "WHERE e.studentID = %s"
    )
    # run query using userID
    coursecursor.execute(query, (userID, ))
    # get results as dict
    courses = coursecursor.fetchall()

    # close DB and cursor
    coursecursor.close() 
    courseDB.close()

    # check if courses were found
    if all(course == {} for course in courses):
        # return error message 
        return f"No courses found for {userName["firstName"]} {userName["lastName"]}."
    else:
        # return list of courses
        return courses
        
def getCourseListInstructor(userID: str) -> list[dict]:
    """
    Function returns a list of course information for a given instructor.
        
    argss: 
        userID (str): id of user
    return: 
        courses (list[dict]): course information (name, course, sec, term) for courses of an instructor 
    """

    # get user name
    userName = getUserNameFromId(userID)

    # open database connection
    courseDB = getDB()
    # cursor fetch will return as dict
    coursecursor = courseDB.cursor(dictionary=True)

    # query for db
    query = (
        "SELECT c.name, s.courseID, s.secID, s.term "
        "FROM courses as c "
        "JOIN sections as s "
        "ON c.courseID = s.courseID "
        "WHERE s.instructorID = %s"
    )
    # run query using userID
    coursecursor.execute(query, (userID, ))
    # get results as dict
    courses = coursecursor.fetchall()

    # close DB and cursor
    coursecursor.close() 
    courseDB.close()

    # check if courses were found
    if all(course == {} for course in courses):
        # return error message 
        return f"No courses found for {userName["firstName"]} {userName["lastName"]}."
    else:
        # add columns
        for course in courses:
            # evaluation responses exist (hasEval)
            if isinstance(getEvalByClass(course["courseID"], course["secID"], course["term"]), str):
                course["hasEval"] = False
            else:
                course["hasEval"] = True
            # evaluation was created (createdEval)
            if isinstance(getClassEval(course["courseID"], course["secID"], course["term"]), str):
                course["createdEval"] = False
            else:
                course["createdEval"] = True
        
        # return list of courses
        return courses

def getCourseListDeptChair(userID: str) -> list[dict]:
    """
    Function returns a list of course information for a given instructor.
        
    args: 
        userID (str): id of user
    return: 
        courses (list[dict]): course information (name, course, sec, term) for courses of an instructor 
    """

    # get dept 
    dept = getDept(userID)

    # get user name
    userName = getUserNameFromId(userID)

    # open database connection
    courseDB = getDB()
    # cursor fetch will return as dict
    coursecursor = courseDB.cursor(dictionary=True)

    # query for db
    query = (
        "SELECT c.name, s.courseID, s.secID, s.term "
        "FROM courses as c "
        "JOIN sections as s "
        "ON c.courseID = s.courseID "
        "WHERE c.deptID = %s"
    )
    # run query using userID
    coursecursor.execute(query, (dept, ))
    # get results as dict
    courses = coursecursor.fetchall()

    # close DB and cursor
    coursecursor.close() 
    courseDB.close()

    # check if courses were found
    if all(course == {} for course in courses):
        # return error message 
        return f"No courses found for {userName["firstName"]} {userName["lastName"]}."
    else:
        # add columns
        for course in courses:
            # evaluation responses exist (hasEval)
            if isinstance(getEvalByClass(course["courseID"], course["secID"], course["term"]), str):
                course["hasEval"] = False
            else:
                course["hasEval"] = True
            # evaluation was created (createdEval)
            if isinstance(getClassEval(course["courseID"], course["secID"], course["term"]), str):
                course["createdEval"] = False
            else:
                course["createdEval"] = True
        
        # return list of courses
        return courses

# Gets the information from an evaluation form & its fields.
# Takes parameters courseID, secID (sectionID), and term)
# returns the evaluationID, title of the field, type of the field, the ID of the field, the options (if any), and the filed subject.
def getEvaluationFormInfo(courseID, secID, term) -> str:
    # establish DB connection & define cursor
    userDB = getDB()
    usercursor = userDB.cursor(dictionary=True)

    # query that gathers the return info based on the parameters.
    query = (
        "SELECT "
            "e.evalID, "
            "ff.title, "
            "ff.fieldType, "
            "ff.fieldID, "
            "ff.options, "
            "ff.fieldSubject, " 
            "ff.required "
        "FROM evaluation AS e "
        "INNER JOIN formField AS ff "
        "ON (e.evalID = ff.evalID) "
        "INNER JOIN sections AS s "
        "ON (e.courseID = s.courseID "
            "AND e.secID = s.secID "
            "AND e.term = s.term) "
        "WHERE e.courseID = %s "
            "AND e.secID = %s "
            "AND e.term = %s"
    )
    usercursor.execute(query, (courseID, secID, term,))
    DBresult_array = usercursor.fetchall() # get all the data

    # close everything
    usercursor.close() 
    userDB.close()

    # Ensure we actually retrieved data.
    if len(DBresult_array) != 0:
        return DBresult_array # array of JSON
    else:
        return "Data not found."

# Ensures this new created form shows under view based on using the eval ID 
    # Avoids changing the flow of the getEvaluationFormInfo which is used for student 
def getEvaluationFormByID(evalID: str) -> list[dict] | str:
    evalDB = getDB()
    evalcursor = evalDB.cursor(dictionary=True)

    query = (
        "SELECT evaluation.evalID, "
        "evaluation.courseID, "
        "formField.title, "
        "formField.fieldType, "
        "formField.fieldID, "
        "formField.options, "
        "formField.fieldSubject "
        "FROM evaluation "
        "INNER JOIN formField "
        "ON evaluation.evalID = formField.evalID "
        "WHERE evaluation.evalID = %s "
        "ORDER BY formField.fieldID"
    )

    evalcursor.execute(query, (evalID,))
    evaluationFormData = evalcursor.fetchall()

    evalcursor.close()
    evalDB.close()

    if evaluationFormData:
        return evaluationFormData
    else:
        return "Evaluation not found."

# Gets the enrollmentID of a student.
# Takes the student's ID, the courseID, secID (sectionID), and the term.
def getEnrollmentId(studentID, courseID, secID, term) -> str:
    # establish DB connection
    userDB = getDB()
    usercursor = userDB.cursor(dictionary=True)

    # query; a simple selection based on the parameters
    query = 'SELECT enrollID, status FROM enrollment WHERE studentID = %s AND courseID = %s AND secID = %s AND term = %s;'
    usercursor.execute(query, (studentID, courseID, secID, term,))
    DBresult_dict = usercursor.fetchall() # fetchOne since there will only be 1 result we need; returned as dict, makes life easier

    # close DB and cursor
    usercursor.close() 
    userDB.close()

    # ensure the enrollment ID was actually found
    if DBresult_dict:
        return DBresult_dict[0]
    else:
        # return error message
        return "Enrollment ID not found for student."

# Insert function; adds the results of a student's evaluation form submission to the database
# Directly manipulates the evalResponse table. Parameters included are all of the fields for the evalResponse table (excluding evalResponseID column, since that one is auto increment)
# Returns either a success or failure message based on a try-catch block.
def submitEvaluation(studentID, response, created_at, last_modified, enrollID, fieldID, evalID) -> str:
    # establish DB connection
    userDB = getDB()
    usercursor = userDB.cursor(dictionary=True)

    # query
    existQuery = (
        'SELECT EXISTS(' \
        'SELECT 1 FROM evaluationStatus '
        'WHERE enrollID = %s AND evalID = %s AND status = "Completed"'
        ') AS evalExists'
    )
        
    # check if the student had already submitted an evaluation for a specific course
    usercursor.execute(existQuery, (enrollID, evalID))
    evalExists = usercursor.fetchone()
        
    # if yes, error message
    if evalExists['evalExists'] == 1:
        return "Error: You have already submitted an evaluation for this class."

    # Insert query.
    query = 'INSERT INTO evalResponse (studentID, response, created_at, last_modified, enrollID, fieldID, evalID) VALUES (%s, %s, %s, %s, %s, %s, %s);'

    # With how sensitive insertions can be, you need a try-except block.
    try:
        usercursor.execute(query, (studentID, response, created_at, last_modified, enrollID, fieldID, evalID,)) # Stage database insert with execute.
        userDB.commit() # Actually change the database by using commit.

        # close DB and cursor
        usercursor.close() 
        userDB.close()

        return "Your course evaluation form was submitted successfully! :D"
    except Exception: # If ANYTHING goes wrong, roll back the changes & return error message.
        userDB.rollback()
        return "An error occured while submitting your course evaluation form. :'("

# Add (like an import) 10 Standard Questions (these are on every form) to the database 
# double check 
def add_standardQuestions(eval_ID, requiredQuestions): 
    db = getDB()
    cursor = db.cursor()

    query = """INSERT INTO formField (fieldID, evalID, title, fieldType, fieldSubject, options) 
    VALUES (%s, %s, %s, %s, %s, %s)"""

    questions = [
        (1, eval_ID, "The instructor presents the subject matter in a clear and understandable way.", "int", "instructor", "1,2,3,4,5,NA"),
        (2, eval_ID, "The instructor uses class time effectively and efficiently.", "int", "instructor", "1,2,3,4,5,NA"),
        (3, eval_ID, "The instructor creates an atmosphere that encourages questions and discussion.", "int", "instructor", "1,2,3,4,5,NA"),
        (4, eval_ID, "The instructor treats students with respect.", "int", "instructor", "1,2,3,4,5,NA"),
        (5, eval_ID, "Exams and assignments are well connected to course objectives.", "int", "course", "1,2,3,4,5,NA"),
        (6, eval_ID, "Assigned materials are relevant to class.", "int", "course", "1,2,3,4,5,NA"),
        (7, eval_ID, "I would recommend this course to other students.", "int", "course", "1,2,3,4,5,NA"),
        (8, eval_ID, "This course has improved my critical thinking skills.", "int", "learning", "1,2,3,4,5,NA"),
        (9, eval_ID, "What did you like most about this course?", "shortText", "misc", None),
        (10, eval_ID, "What suggestions do you have for improving this course?", "shortText", "misc", None)
                ]

    cursor.executemany(query, questions)
    db.commit()

    # add required true to questions in requiredQuestions
    if requiredQuestions:
        placeholders = ", ".join(["%s"] * len(requiredQuestions))
        updateRequiredQuery = (
            "UPDATE formField " 
            "SET required = 1 " 
            "WHERE evalID = %s "
            f"AND fieldID in ({placeholders})"
        )
        cursor.execute(updateRequiredQuery, (eval_ID, *requiredQuestions))
        db.commit()

    cursor.close()
    db.close()

# Allows a Department Chair to create an evaluation 
def createEvaluation(evalID, creator, secID, courseID, term, customName, deadline, requiredQuestions, anon):
    db = getDB()
    cursor = db.cursor()

    # Check if an evaluation already exists
    checkQuery = """
        SELECT evalID
        FROM evaluation
        WHERE secID = %s AND courseID = %s AND term = %s
    """
    cursor.execute(checkQuery, (secID, courseID, term))
    existingEvaluation = cursor.fetchone()

    if existingEvaluation:
        cursor.close()
        db.close()
        return "An evaluation already exists for this course section and term."

    query = """INSERT INTO evaluation (evalID, creator, secID, courseID, term, customName, deadline, anon)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"""

    cursor.execute(query, (evalID, creator, secID, courseID, term, customName, deadline, anon))
    db.commit()

    add_standardQuestions(evalID, requiredQuestions)

    cursor.close()
    db.close()

    return evalID

def isClosedEval(evalID: str) -> bool:
    """
    Returns if the evaluation of a given ID is a closed (True) or open (False) evalutation

    args: 
        evalID (str): ID of an evaluation 
    return:
        isClosed (bool): if true the evaluation is closed, if false the evaluation is open
    """
    # open database connection
    evalDB = getDB()
    evalcursor = evalDB.cursor()

    # query
    query = "SELECT anon FROM evaluation WHERE evalID = %s"
    evalcursor.execute(query, (evalID,))

    # get results as dict
    anon = evalcursor.fetchone()

    # close connection
    evalcursor.close()
    evalDB.close()

    # check if retrieved value
    if anon[0] == "Closed":
        isClosed = True
    elif anon[0] == "Open":
        isClosed = False
    else:
        isClosed = f"There is no evaluation with ID: '{evalID}'"

    return isClosed

def getClosedEvals() -> list[str]:
    """
    Returns list of evalIDs for closed (anonymous) evaluations

    args: 
        N/A
    return:
        closedEvals (list[str]): list of evaluation IDs for evaluations marked closed
    """
    # open database connection
    evalDB = getDB()
    evalcursor = evalDB.cursor()

    # query
    query = "SELECT evalID FROM evaluation WHERE anon = 'Closed'"
    evalcursor.execute(query)

    # get results as dict
    anon = evalcursor.fetchall()

    # close connection
    evalcursor.close()
    evalDB.close()

    # turn into list
    closedEvals = [a[0] for a in anon] 

    # list of evalIDs for closed evaluations
    return closedEvals


def getEvalListStudent(studentID: str) -> list[dict]:
    """
    Returns all evaluations assigned to a student, including their current status.
    attrs:
        studentID (str): ID of student
    return:
        evalList (list[dict]): List of assigned evaluations
    """

    evalDB = getDB()

    # fetch 
    evalcursor = evalDB.cursor(dictionary=True)

    query = (
        "SELECT "
            "enrol.studentID, "
            "eval.evalID, "
            "enrol.courseID, "
            "enrol.secID, "
            "enrol.term, "
            "c.name, "
            "enrol.enrollID, "
            "eval.deadline, " 
            "eval.anon, "
            "response_mod.last_modified, "
            "CASE "
                "WHEN ev_st.status = 'Completed' THEN 'Completed' " 
                "WHEN response_mod.last_modified IS NOT NULL THEN 'In Progress' " 
                "ELSE COALESCE(ev_st.status, 'Not Started') " 
            "END AS status, "
            "CASE "
                "WHEN eval.deadline IS NOT NULL AND eval.deadline < NOW() "
                "AND COALESCE(ev_st.status, 'Not Started') != 'Completed' "
                "THEN 'Past Due' "
                "WHEN ev_st.status = 'Completed' THEN 'Completed' "
                "WHEN response_mod.last_modified IS NOT NULL THEN 'In Progress' "
                "ELSE 'Not Started' "
            "END AS displayStatus "
        "FROM enrollment AS enrol "
        "JOIN evaluation AS eval "
            "ON enrol.courseID = eval.courseID "
            "AND enrol.secID = eval.secID "
            "AND enrol.term = eval.term "
        "JOIN courses AS c " 
            "ON eval.courseID = c.courseID "
        "LEFT JOIN evaluationStatus AS ev_st "
            "ON enrol.enrollID = ev_st.enrollID "
            "AND eval.evalID = ev_st.evalID "
        "LEFT JOIN ( "
            "SELECT enrollID, evalID, MAX(last_modified) AS last_modified "
            "FROM evalResponse "
            "GROUP BY enrollID, evalID "
        ") AS response_mod "
            "ON enrol.enrollID = response_mod.enrollID "
            "AND eval.evalID = response_mod.evalID "
        "WHERE enrol.studentID = %s "
            "AND enrol.status = 'Enrolled' " 
        "ORDER BY eval.evalID"
    )

    evalcursor.execute(query, (studentID,))

    # get results as dict
    evalList = evalcursor.fetchall()

    evalcursor.close()
    evalDB.close()

    # if empty return error message
    if not evalList:
        return "No evaluation responses found."
    return evalList

# Edit Evaluation Form 
def edit_evaluationQuestion(eval_ID, field_ID, title, fieldType, fieldSubject, options):
    db = getDB() 
    cursor = db.cursor() 

    query = """UPDATE formField SET title = %s, fieldType = %s, fieldSubject=%s, options = %s 
    WHERE evalID = %s AND fieldID = %s"""
    values = (title, fieldType, fieldSubject, options, eval_ID, field_ID)

    cursor.execute(query,values)
    db.commit()

    updatedQuestion = cursor.rowcount

    cursor.close()
    db.close()

    return updatedQuestion



def getEnrollmentByID(enrollID: int) -> dict:
    """
    Returns enrollment information for a given enrollment ID.
    """
    evalDB = getDB()
    evalcursor = evalDB.cursor(dictionary=True)

    # query for enrollment
    query = ( "SELECT studentID, courseID, secID, term " "FROM enrollment " "WHERE enrollID = %s")

    evalcursor.execute(query, (enrollID,))
    enrollment = evalcursor.fetchone()

    evalcursor.close()
    evalDB.close()

    return enrollment

# List just the courses with Open Evaluations 
def getDeptEvaluationCourses(userID: str) -> list[dict]:
    """Return courses in the department that have open evaluations."""

    dept = getDept(userID)

    db = getDB()
    cursor = db.cursor(dictionary=True)

    query = (
        "SELECT c.courseID, c.name, COUNT(DISTINCT e.evalID) AS openSectionCount "
        "FROM evaluation AS e "
        "JOIN courses AS c "
        "ON e.courseID = c.courseID "
        "JOIN sections AS s "
        "ON e.courseID = s.courseID "
        "AND e.secID = s.secID "
        "AND e.term = s.term "
        "JOIN instructor AS i "
        "ON s.instructorID = i.userID "
        "WHERE i.deptID = %s "
        "AND e.deadline > NOW() "
        "GROUP BY c.courseID, c.name "
        "ORDER BY c.name"
    )

    cursor.execute(query, (dept,))
    courses = cursor.fetchall()

    cursor.close()
    db.close()

    return courses

# Lists the sections for each respective course 
def getDeptCourseSections(userID: str, courseID: int) -> list[dict]:
    """Return open evaluation sections for a course in the chair's department."""

    dept = getDept(userID)

    db = getDB()
    cursor = db.cursor(dictionary=True)

    query = (
        "SELECT e.evalID, e.courseID, e.secID, e.term, e.deadline "
        "FROM evaluation AS e "
        "JOIN courses AS c "
        "ON e.courseID = c.courseID "
        "WHERE c.deptID = %s " # belongs to the chair 
        "AND e.courseID = %s " # limits to specific course 
        "AND e.deadline > NOW() " 
        "ORDER BY e.secID"
    )

    cursor.execute(query, (dept, courseID))
    sections = cursor.fetchall()

    cursor.close()
    db.close()

    return sections

# Gets the student submitted evaluations corresponding to the chosen course and section
def getDeptSectionSubmissions(userID: str, evalID: str) -> list[dict]:
    """Return student submissions for an evaluation in the chair's department."""

    dept = getDept(userID)

    db = getDB()
    cursor = db.cursor(dictionary=True)

    query = (
        "SELECT DISTINCT er.studentID, u.firstName, u.lastName, e.evalID "
        "FROM evaluation AS e "
        "JOIN sections AS s "
        "ON e.courseID = s.courseID "
        "AND e.secID = s.secID "
        "AND e.term = s.term "
        "JOIN instructor AS i "
        "ON s.instructorID = i.userID "
        "JOIN evalResponse AS er "
        "ON e.evalID = er.evalID "
        "JOIN user AS u "
        "ON er.studentID = u.userID "
        "WHERE i.deptID = %s "
        "AND e.evalID = %s "
        "ORDER BY u.lastName, u.firstName"
    )

    cursor.execute(query, (dept, evalID))
    submissions = cursor.fetchall()

    cursor.close()
    db.close()

    return submissions

# Gets the instructor & dept. chair associated with an evaluation form
# Takes parameters studentID & evalID
# returns a dictionary of the instructor & chair if it was found, otherwise returns string
def getEvaluationInstructorAndChair(studentID, evalID) -> str:
    # establish DB connection & define cursor
    userDB = getDB()
    usercursor = userDB.cursor(dictionary=True)

    # query that gathers the return info based on the parameters.
    query = (
        "SELECT distinct e.creator, d.chair, s.instructorID AS instructor "
            "FROM evaluation AS e "
        "INNER JOIN evalResponse AS er " 
            "ON (e.evalID = er.evalID) "
        "INNER JOIN sections AS s "
            "ON ("
                "e.secID = s.secID "
                "AND e.courseID = s.courseID "
                "AND e.term = s.term"
            ")"
        "INNER JOIN courses as c "
            "ON (e.courseID = c.courseID) "
        "INNER JOIN dept AS d " 
            "ON (c.deptID = d.ID) "
       "WHERE er.studentID = %s "
            "AND er.evalID = %s "
    )


    usercursor.execute(query, (studentID, evalID,))
    DBresult_dict = usercursor.fetchone() # get all the data

    # close everything
    usercursor.close() 
    userDB.close()

    # Ensure we actually retrieved data.
    if DBresult_dict != None:
        return DBresult_dict # array of JSON
    else:
        return "Data not found."

# Gets the enrollmentID of a student.
# Takes the student's ID, the courseID, secID (sectionID), and the term.
def getUnevaluatedStudentCourses(studentID) -> str:
    # establish DB connection
    userDB = getDB()
    usercursor = userDB.cursor(dictionary=True)

    # query; a simple selection based on the parameters
    query = (
        "SELECT "
            "DISTINCT " 
            "evalID, "
            "course_name as name, "
            "courseID, "
            "secID, "
            "term, "
            "deadline, " 
            "last_modified, "
            "status AS displayStatus "
        "FROM student_evaluations_view "
        "WHERE status NOT IN ('Completed', 'Past Due')"
        "AND studentID = %s;"
    )
    usercursor.execute(query, (studentID,))
    DBresult_array = usercursor.fetchall()

    # close DB and cursor
    usercursor.close() 
    userDB.close()

    # ensure the enrollment ID was actually found
    if len(DBresult_array) > 0:
        return DBresult_array
    else:
        # return error message
        return "No courses found for student."
# Create a User
# This function enters new users into the database 
def createUser(userID, firstName, lastName, email, role, deptID):
    db = getDB()
    cursor = db.cursor()

    try:
        query = """
            INSERT INTO `user` (userID, firstName, lastName, email, role)
            VALUES (%s, %s, %s, %s, %s)
        """

        values = (userID, firstName, lastName, email, role)

        cursor.execute(query, values)

        # If the user is a student, create a student record
        if role == 'stu':
            cursor.execute("""
                SELECT MAX(CAST(studentID AS UNSIGNED))
                FROM student
                WHERE studentID REGEXP '^[0-9]+$'
            """)

            result = cursor.fetchone()
            studentID = str((result[0] or 100000) + 1)

            cursor.execute("""
                INSERT INTO student (userID, studentID)
                VALUES (%s, %s)
            """, (userID, studentID))

        # Instructor or Department Chair: generate instructorID
        elif role in ('ins', 'dc'):
            cursor.execute("""
                SELECT MAX(CAST(instructorID AS UNSIGNED))
                FROM instructor
                WHERE instructorID REGEXP '^[0-9]+$'
            """)

            result = cursor.fetchone()
            instructorID = str((result[0] or 100000) + 1)

            cursor.execute("""
                INSERT INTO instructor (userID, deptID, instructorID)
                VALUES (%s, %s, %s)
            """, (userID, deptID, instructorID))

        # School Administrator: generate adminID
        elif role == 'sca':
            cursor.execute("""
                SELECT MAX(CAST(adminID AS UNSIGNED))
                FROM schoolAdmin
                WHERE adminID REGEXP '^[0-9]+$'
            """)
            result = cursor.fetchone()
            adminID = str((result[0] or 100000) + 1)

            cursor.execute("""
                INSERT INTO schoolAdmin (userID, adminID)
                VALUES (%s, %s)
            """, (userID, adminID))

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        cursor.close()
        db.close()

def generateUserID(lastName):
    db = getDB()
    cursor = db.cursor()

    # Get the first three letters of the last name
    prefix = lastName[:3].upper()

    # Find existing user IDs with this prefix 
    # (to ensure same last name doesnt repeat ID)
    query = """
        SELECT userID
        FROM `user`
        WHERE userID LIKE %s
    """

    cursor.execute(query, (prefix + "%",))
    results = cursor.fetchall()

    # Find the next available number
    highestNumber = 0

    for result in results:
        number = int(result[0][3:])
        if number > highestNumber:
            highestNumber = number

    newUserID = prefix + str(highestNumber + 1).zfill(3)

    cursor.close()
    db.close()

    return newUserID

def getDepartments():
    db = getDB()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT ID, code, title
        FROM dept
        ORDER BY title
    """)

    departments = cursor.fetchall()

    cursor.close()
    db.close()

    return departments

# Allow students to save questions they filled out 
def saveEvalResponse(studentID, enrollID, evalID, fieldID, response):
    """
    Inserts a new student response or updates an existing response.
    """

    evalDB = getDB()
    evalcursor = evalDB.cursor()

    try: 
        query = ( "SELECT evalResponseID FROM evalResponse " 
        "WHERE enrollID = %s AND evalID = %s AND fieldID = %s")

        evalcursor.execute(query, (enrollID, evalID, fieldID))
        existingResponse = evalcursor.fetchone()

        if existingResponse:
            query = ("UPDATE evalResponse SET response = %s, last_modified = CURRENT_TIMESTAMP "
                "WHERE evalResponseID = %s")
            evalcursor.execute(query, (response, existingResponse[0]))

        else:
            query = ( "INSERT INTO evalResponse (studentID, enrollID, evalID, fieldID, response, created_at, last_modified) "
                "VALUES (%s, %s, %s, %s, %s, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)")
            evalcursor.execute( query, (studentID, enrollID, evalID, fieldID, response) )

        evalDB.commit()
        return "Response saved successfully."
    
    except Exception as e: 
        evalDB.rollback()
        return f"Error saving response: {e}"

    finally: 
        evalcursor.close()
        evalDB.close()

# Fetch the saved student responses 
def getEvalResponses(enrollID: int, evalID: str) -> list[dict]:
    """
    Returns previously saved responses for a student evaluation.
    """

    evalDB = getDB() 
    evalcursor = evalDB.cursor(dictionary=True) 

    query = ( "SELECT fieldID, response, created_at, last_modified "
    "FROM evalResponse WHERE enrollID = %s AND evalID = %s ORDER BY fieldID" )

    evalcursor.execute(query, (enrollID, evalID))
    evalResponses = evalcursor.fetchall()

    evalcursor.close()
    evalDB.close()

    return evalResponses

# Saves the new status of the evaluation (Not Started, In Progress, Completed)
def saveEvalStatus(enrollID: int, evalID: str, status: str):
    """
    Inserts or updates the status of a student's evaluation.
    attrs:
        enrollID (int): Student enrollment ID
        evalID (str): Evaluation ID
        status (str): Not Started, In Progress, or Completed
    """

    evalDB = getDB()
    evalcursor = evalDB.cursor()

    query = ( "INSERT INTO evaluationStatus (enrollID, evalID, status) VALUES (%s, %s, %s) "
        "ON DUPLICATE KEY UPDATE status = VALUES(status)")

    evalcursor.execute(query, (enrollID, evalID, status) )
    evalDB.commit()

    evalcursor.close()
    evalDB.close()

# Retrieves the evaluation status (for web app)
def getEvalStatus(enrollID: int, evalID: str) -> str:
    """
    Returns the current status of a student's evaluation.
    """
    evalDB = getDB()
    evalcursor = evalDB.cursor(dictionary=True)

    query = ( "SELECT status " "FROM evaluationStatus WHERE enrollID = %s AND evalID = %s")

    evalcursor.execute(query, (enrollID, evalID) )
    status = evalcursor.fetchone()

    evalcursor.close()
    evalDB.close()

    if status:
        return status["status"]

    return "Not Started"

# Gets the evaluation form field titles, along with the type & options of the fields.
# Takes the instructorID associated with the evaluation form that the form fields are from.
# returns the form field title, the form field type (int, float, str, etc.), and the options
def getInstructorEvaluationFormFields(instructorID) -> str:
    # establish DB connection & define cursor
    userDB = getDB()
    usercursor = userDB.cursor(dictionary=True)

    # query that gathers the return info based on the parameters.
    query = (
        "select distinct formField.title, formField.fieldType, formField.options FROM formField INNER JOIN evaluation ON (formField.evalID = evaluation.evalID) INNER JOIN sections ON (evaluation.courseID = sections.courseID AND evaluation.secID = sections.secID AND evaluation.term = sections.term) INNER JOIN evaluationStatus ON (evaluation.evalID = evaluationStatus.evalID) WHERE sections.instructorID = %s AND evaluationStatus.status = 'Completed';"
    )
    usercursor.execute(query, (instructorID,))
    DBresult_array = usercursor.fetchall() # get all the data

    # close everything
    usercursor.close() 
    userDB.close()

    # Ensure we actually retrieved data.
    if len(DBresult_array) != 0:
        return DBresult_array # array of JSON
    else:
        return "No evaluation form field data was found."

# Gets the evaluation form field responses for all evaluations associated with an instructor, aka all the responses across all courses for an instructor.
# Takes the instructorID associated with the courses that are associated with the evlauation form fields' evaluation form.
# returns the form field title, the evaluation ID, the form field ID, and the response itself.
def getEvaluationFormResponses(instructorID) -> str:
    # establish DB connection & define cursor
    userDB = getDB()
    usercursor = userDB.cursor(dictionary=True)

    # query that gathers the return info based on the parameters.
    query = (
        "select formField.title, evalResponse.evalID, evalResponse.fieldID, evalResponse.response FROM formField INNER JOIN evalResponse ON (formField.evalID = evalResponse.evalID AND formField.fieldID = evalResponse.fieldID) INNER JOIN evaluationStatus ON (evalResponse.evalID = evaluationStatus.evalID) WHERE evalResponse.evalID IN (SELECT evaluation.evalID FROM evaluation INNER JOIN sections ON (evaluation.courseID = sections.courseID AND evaluation.secID = sections.secID AND evaluation.term = sections.term) WHERE sections.instructorID = %s) AND evaluationStatus.status = 'Completed';"
    )
    usercursor.execute(query, (instructorID,))
    DBresult_array = usercursor.fetchall() # get all the data

    # close everything
    usercursor.close() 
    userDB.close()

    # Ensure we actually retrieved data.
    if len(DBresult_array) != 0:
        return DBresult_array # array of JSON
    else:
        return "No field responses were found."

def enrollUser(studentID, courseID, secID, term):
    """
    Enrolls a student in a course section if they are not already enrolled.
    """

    # Check if student is already enrolled
    enrollment = getEnrollmentId(studentID, courseID, secID, term)
    if enrollment != "Enrollment ID not found for student.":

        # case 1: student already enrolled 
        # Student is already actively enrolled
        if enrollment['status'] == 'Enrolled':
            return False

        # case 2: student re-enrolled (preserves ID)
        # Student was previously removed; reactivate enrollment
        enrollDB = getDB()
        enrollcursor = enrollDB.cursor()

        query = """
            UPDATE enrollment
            SET status = 'Enrolled', removed_at = NULL
            WHERE enrollID = %s;
        """

        enrollcursor.execute(query, (enrollment['enrollID'],))
        enrollDB.commit()

        enrollcursor.close()
        enrollDB.close()

        return True

    # case 3: new enrollmet 
    # Generate a new enrollment ID
    enrollID = generateEnrollmentID()

    # Insert the new enrollment into the database
    enrollDB = getDB()
    enrollcursor = enrollDB.cursor()

    query = """INSERT INTO enrollment (enrollID, studentID, secID, courseID, term)
        VALUES (%s, %s, %s, %s, %s); """

    enrollcursor.execute(query, (enrollID, studentID, secID, courseID, term))
    enrollDB.commit()

    enrollcursor.close()
    enrollDB.close()

    return True

def generateEnrollmentID():
    """
    Generates a new enrollment ID.
    """

    enrollDB = getDB()
    enrollcursor = enrollDB.cursor()

    #gets the next highest enrollment number 
    query = "SELECT MAX(enrollID) FROM enrollment;"
    enrollcursor.execute(query)

    enrollID = enrollcursor.fetchone()[0]

    enrollcursor.close()
    enrollDB.close()

    return enrollID + 1

def getAllSections():
    """
    Retrieves all available course sections.
    """

    sectionDB = getDB()
    sectioncursor = sectionDB.cursor(dictionary=True)

    # get all sections for a specific course 
    query = """ SELECT s.secID, s.courseID, s.term , c.name 
    FROM sections AS s JOIN courses AS c ON s.courseID = c.courseID
    ORDER BY s.courseID, s.term, s.secID;"""

    sectioncursor.execute(query)
    sections = sectioncursor.fetchall()

    sectioncursor.close()
    sectionDB.close()

    return sections

def getAllStudents():
    """
    Retrieves all students from the user table.
    """

    # Establish database connection
    studentDB = getDB()
    studentcursor = studentDB.cursor(dictionary=True)

    # use inner join to ensure only users in the student table. 
    query = """
        SELECT u.firstName, u.lastName, u.userID
        FROM user u
        INNER JOIN student s ON u.userID = s.userID 
        ORDER BY u.lastName, u.firstName;
    """

    studentcursor.execute(query)
    students = studentcursor.fetchall()

    studentcursor.close()
    studentDB.close()

    return students

def getStudentEnrollments():
    """
    Retrieves all course sections that each student is enrolled in.
    """
    enrollDB = getDB()
    enrollcursor = enrollDB.cursor(dictionary=True)

    query = """
        SELECT s.userID, e.courseID, e.secID, e.term
        FROM student AS s
        JOIN enrollment AS e
        ON s.userID = e.studentID
        WHERE e.status = 'Enrolled'; 
    """ # note: only want enrolled students

    enrollcursor.execute(query)
    enrollments = enrollcursor.fetchall()

    enrollcursor.close()
    enrollDB.close()

    return enrollments

def removeStudentEnrollment(enrollID):
    """
    Marks a student's course enrollment as inactive.
    Records unfinished evaluations and their responses. 
    Records the date and time of removal.
    """

    enrollDB = getDB()
    enrollcursor = enrollDB.cursor()

    # Delete responses for unfinished evaluations
    query = """
        DELETE er
        FROM evalResponse AS er
        JOIN evaluationStatus AS es
        ON er.enrollID = es.enrollID
        AND er.evalID = es.evalID
        WHERE es.enrollID = %s
        AND es.status IN ('Not Started', 'In Progress');
    """

    enrollcursor.execute(query, (enrollID,))

    # Delete unfinished evaluation status records
    query = """
        DELETE FROM evaluationStatus
        WHERE enrollID = %s
        AND status IN ('Not Started', 'In Progress');
    """

    enrollcursor.execute(query, (enrollID,))

    # Mark enrollment as inactive
    query = """
        UPDATE enrollment
        SET status = 'Inactive', removed_at = CURRENT_TIMESTAMP
        WHERE enrollID = %s;
    """

    enrollcursor.execute(query, (enrollID,))
    enrollDB.commit()

    enrollcursor.close()
    enrollDB.close()

    return True

def getEnrollmentsByStudent(studentID):
    """
    Retrieves all active course enrollments for a specific student.
    """

    enrollDB = getDB()
    enrollcursor = enrollDB.cursor(dictionary=True)

    query = """
        SELECT e.enrollID, e.courseID, e.secID, e.term, c.name
        FROM enrollment AS e
        JOIN courses AS c
        ON e.courseID = c.courseID
        WHERE e.studentID = %s
        AND e.status = 'Enrolled'
        ORDER BY c.name;
    """

    enrollcursor.execute(query, (studentID,))
    enrollments = enrollcursor.fetchall()
    enrollcursor.close()
    enrollDB.close()

    return enrollments

def getAllActiveEnrollments():
    """
    Retrieves all active student enrollments.
    """

    enrollDB = getDB()
    enrollcursor = enrollDB.cursor(dictionary=True)

    query = """
        SELECT e.enrollID, e.studentID, e.courseID, e.secID, e.term, c.name
        FROM enrollment AS e
        JOIN courses AS c
        ON e.courseID = c.courseID
        WHERE e.status = 'Enrolled'
        ORDER BY e.studentID, c.name;
    """

    enrollcursor.execute(query)
    enrollments = enrollcursor.fetchall()

    enrollcursor.close()
    enrollDB.close()

    return enrollments
