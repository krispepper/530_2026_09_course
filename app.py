"""
File: 
    app.py 
Purpose: 
    This file tells the website what to do when a user navigates the various pages.
    It handles user requests, such as navigating through different pages, submitting forms, and clicking links.
    It retrieves and saves user information in the database. 

    More specifically, it is responsibile for: 
        · Creating and running the Flask app 
        · Defining the routes (URLs) of the website 
        · Handlering user requests: 
            · Receives information from the web application 
            · Communications with the database to retrieve or save information
        · Passing information to HTML templates to be displayed on the website

Creator: 
    Faith 
Creation Date: 
    November 8th

Modifiers: 
    Carrie, Faith, Hugo, Ryan 
Last Modification Date: 
    December 15th
"""

import os, re
from datetime import datetime
from statistics import mode

from dotenv import load_dotenv
from mysql.connector import IntegrityError
from flask import Flask, redirect, render_template, request, send_file, session, url_for, request, jsonify 

from constants import ROLE, standardQuestions
from database import (
    canViewRoster,
    createEvaluation,
    getClosedEvals,
    getCourseDept,
    getCourseListDeptChair,
    getCourseListInstructor,
    getCourseListStudent,
    getCourseName,
    getDeptCourseSections,
    getDeptEvaluationCourses,
    getDeptSectionSubmissions,
    getEnrollmentId,
    getEvalListInstructor,
    getEvalListStudent,
    getEvaluationFormByID,
    getEvaluationFormInfo,
    getEvaluationInstructorAndChair,
    getEvalResponses, 
    getEvalStatus, 
    getInstructorByCourse,
    getRoleID,
    getRoster,
    getSpecEval,
    getUserNameFromId,
    getUserRole,
    getUsersInfo,
    isClosedEval,
    submitEvaluation,
    getUnevaluatedStudentCourses,
    createUser,
    generateUserID, 
    getDepartments,
    saveEvalResponse,
    saveEvalStatus,
    getInstructorEvaluationFormFields,
    getEvaluationFormResponses,
    getAllStudents, 
    getAllSections, 
    enrollUser, 
    getStudentEnrollments,
    removeStudentEnrollment,
    getAllActiveEnrollments,
)

from evaluation import getUniqueEvalList
from export import exportCSVCourse, exportXlsxCourse

load_dotenv()

app = Flask(__name__) 

PORT = os.getenv("PORT")
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")


@app.route("/",strict_slashes = False)
def index():
    return render_template('base.html')

@app.route("/welcome")
def welcome():
    return render_template("base.html")

# routes to the login page. dynamically generates user options for the dropdown
@app.route("/login")
def login():
    userData = getUsersInfo()
    return render_template("login.html", userData = userData)

# intermediary between /login & /home for proper handling of form data.
@app.route("/login-handler", strict_slashes = False, methods=['POST'])
def loginHandler():
    userID = request.form.get("userID")
    return redirect(url_for('home', userID=userID))

# where a user is brought to after a login attempt
@app.route("/home/<userID>")
def home(userID):

    # get all of the valid IDs
    userData = getUsersInfo()
    validUserIDS = [userData[i]["userID"] for i in range(len(userData))]

    # Gets the role of the user.
    userRole = getUserRole(userID) 

    # get user role ID
    roleID = getRoleID(userID)
    
    # checks if userID specified is valid
    if userID in validUserIDS:

        #get full name for displaying to the user
        userName = getUserNameFromId(userID)
        firstName = userName["firstName"]
        lastName = userName["lastName"]
        if userRole == ROLE.deptChair.value:
          isDeptChair = True
        else:
          isDeptChair = False
  

        return render_template(
          'homepage.html', 
          userID = userID, 
          firstName = firstName, 
          lastName = lastName, 
          isDeptChair = isDeptChair, 
          userRole = userRole,
          roleID = roleID,
          ROLE = ROLE,
          globalRole = userRole
        )
    
    else:
        # return error message; will appear if user attempts to type in url with an invalid userID
        return render_template("error.html", msg = "Error reaching homepage. User ID specified does not exist.", globalRole = userRole)

# Student view for courses with evaluations to complete.
@app.route("/student/<userID>")
def student(userID):
    funny = "Time to evaluate your Professor 0.o" # I am laughter
    #studentCourses = getUnevaluatedStudentCourses(userID) # gathers courses a student is in

    # retrieve all evaluations assigned to the student
    courseInfo = getEvalListStudent(userID) # gathers courses a student is in

    # retrieve the student's account role and name
    role = getUserRole(userID)
    relatedView = True
    name = getUserNameFromId(userID)

    if role == "stu":
        # if a student does not have courses...
        if isinstance(courseInfo, str):
            return render_template("studentEvalsToDo.html", 
                                   noEvals = courseInfo, 
                                   userID = userID, 
                                   relatedView = relatedView, 
                                   firstName = name["firstName"], 
                                   lastName = name["lastName"], 
                                   globalRole = role)
        
        # if a student has courses...

        # if not past-due, limit the courses shown to not started and in-progress
        courseInfo = [ evaluation for evaluation in courseInfo 
            if evaluation["displayStatus"] != "Past Due" ]

        # if student has no remaining evaluations to complete.. 
        if not courseInfo: 
            noEvals = "You have no evaluations to complete."
            return render_template("studentEvalsToDo.html", 
                                   noEvals = noEvals, 
                                   userID = userID, 
                                   relatedView = relatedView, 
                                   firstName = name["firstName"], 
                                   lastName = name["lastName"], 
                                   globalRole = role)

        # Display the remaining evaluations needed to be completed
        return render_template("studentEvalsToDo.html", 
                                msg = funny, 
                                userID = userID, 
                                courseInfo = courseInfo, 
                                relatedView = relatedView, 
                                firstName = name["firstName"], 
                                lastName = name["lastName"], 
                                globalRole = role)

    # if role is not a student, then no access to page 
    else:
        relatedView = False
        return render_template("studentEvalsToDo.html", 
                               msg = funny, 
                               userID = userID, 
                               relatedView = relatedView, 
                               firstName = name["firstName"], 
                               lastName = name["lastName"], 
                               globalRole = role)

# Where students fill out an evaluation form for a selected class.
@app.route("/student/<userID>/eval-<courseID>-<secID>-<term>")
def evaluationPage(userID, courseID, secID, term):
    evaluationFormData = getEvaluationFormInfo(courseID, secID, term) # Get all the data associated with the evaluation & the fields

    # Gather additional information to prepare for form insertion into the database & for student viewing purposes
    evalID = evaluationFormData[0]["evalID"]
    instructorID = getInstructorByCourse(courseID, secID, term)
    instructorName = getUserNameFromId(instructorID)
    courseName = getCourseName(courseID)
    role = getUserRole(userID)
    isClosed = isClosedEval(evalID)
    # If a user is trying to fill out an evaluation form that is not supposed to be accessible to them, then they are prevented from filling out the form.
    relatedView = True
    enrollmentData = getEnrollmentId(userID, courseID, secID, term)
    if enrollmentData == "Enrollment ID not found for student.":
        relatedView = False
        return render_template("fillEvaluationPage.html", userID = userID, role = role, relatedView = relatedView, globalRole = role)
    enrollID = enrollmentData["enrollID"]

    # Retrieve previously saved responses 
    savedResponses = getEvalResponses(enrollID, evalID)

    # Retrieve previous evaluation status
    status = getEvalStatus(enrollID, evalID)
    # If saved responses exist, mark evaluation as in progress
    if savedResponses and status == "Not Started":
        status = "In Progress"
    print("DEBUG STATUS:", status)
    print("DEBUG SAVED RESPONSES:", savedResponses)

    # Check if evaluation is past due
    studentEvaluations = getEvalListStudent(userID)
    for evaluation in studentEvaluations:
        if evaluation["evalID"] == evalID:
            status = evaluation["displayStatus"]
            break

    fieldAmount = len(evaluationFormData) # The amount of fields an evaluation has

    return render_template(
        "fillEvaluationPage.html", 
        evaluationFormData = evaluationFormData, 
        evalID = evalID, 
        userID = userID, 
        instructorName = instructorName, 
        courseName = courseName, 
        enrollID = enrollID, 
        fieldAmount = fieldAmount, 
        isClosed = isClosed,
        savedResponses = savedResponses,
        relatedView = relatedView, 
        globalRole = role, 
        status=status,
        )

# Evaluation submission page, regardless of whether insertion was successful or not
@app.route("/student/<userID>/evaluation-submission-handler", strict_slashes = False, methods=['POST'])
def evaluationSubmissionHandler(userID):
    role = getUserRole(userID)

    # Gather the form data from the form submission
    formData = request.form.to_dict()
    action=formData["action"] # tell flask what the student chose to do

    # Splice the form data into easier-to-manage chunks. Will be used when adding form data to database.
    enrollID = formData["enrollID"]
    evalID = formData["evalID"]

    # ensure can only submit once
    currentStatus = getEvalStatus(enrollID,evalID)
    if currentStatus == "Completed":
        submissionStatus = "This evaluation has already been submitted."
        return render_template(
            "studentEvalSubmission.html",
            formData=formData,
            userID=userID,
            submissionStatus=submissionStatus,
            globalRole=role
        )

    dateAndTime = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    fieldAmount = int(formData["fieldAmount"]) # The amount of fields an evaluation has

    submissionStatus = "" # Will display to user whether form data was successfully submitted and added to the database
    
    savedResponses = getEvalResponses(enrollID, evalID)

    # Create a dictionary to quickly look up existing responses by fieldID
    savedResponseDict = {response["fieldID"]: response["response"]
        for response in savedResponses}
    
    for i in range(1, fieldAmount+1): # We look at each field in an evaluation
        fieldID = i
        currentField = f"field{fieldID}" # Will become "field1" for example; used to index the formData dict obtained from the form submission
        response = formData[currentField]

        # Only save if new or modified response
        if fieldID not in savedResponseDict or savedResponseDict[fieldID] != response: 
            submissionStatus = saveEvalResponse(userID, enrollID, evalID, fieldID, response)
            if submissionStatus != "Response saved successfully.": # If something went wrong, we stop immediately and return an error message
                return render_template(
                    "studentEvalSubmission.html", 
                    formData = formData, 
                    userID = userID, 
                    submissionStatus = submissionStatus, 
                    globalRole = role
                    )

    # if student hits the save button, they are in-progress
    if action == "save":
        saveEvalStatus(enrollID, evalID, "In Progress")
        submissionStatus = "Your evaluation progress has been saved!"

    # if student hits the submit button, they are completed 
    elif action == "submit":
        saveEvalStatus(enrollID, evalID, "Completed")
        submissionStatus = "Your evaluation has been submitted!"

    # If nothing went wrong, we return a success message
    return render_template("studentEvalSubmission.html", formData = formData, userID = userID, submissionStatus = submissionStatus, globalRole = role)

@app.route("/view-evals-list/<userID>", strict_slashes=False)
def viewEvaluationsList(userID):
    """Route for viewing evaluation list."""
    # check user type
    role = getUserRole(userID)

    # get user name
    name = getUserNameFromId(userID)
    
    # get list of closed evaluation IDs
    closedEvals = getClosedEvals()

    if role == ROLE.instructor.value:
        # get eval responses
        evals = getEvalListInstructor(userID)
    elif role == ROLE.student.value:
        # get eval responses
        evals = getEvalListStudent(userID)
    elif role == ROLE.deptChair.value:
        # get eval responses
        evals = getDeptEvaluationCourses(userID)

        for course in evals: 
            course["sections"] = getDeptCourseSections( userID, course["courseID"] )
        
        return render_template(
            "viewDeptCourses.html",
            evals=evals,
            userID=userID,
            closedEvals=closedEvals,
            globalRole = role
        )
    
    else:
        # render view for error
        return render_template(
            "error.html", 
            msg = ("That's weird. You have no role. " 
            "OR you're a school admin and that access "
            "is under construction."),
            userID = userID,
            globalRole = role
            )

    # check if evals returned error message 
    if isinstance(evals, str):
        # render view for viewEvaluations with error msg
        return render_template(
            "viewEvaluationsList.html",  
            userID=userID,
            msg=evals,
            role=role,
            ROLE=ROLE,
            name = name,
            globalRole = role
            ) # go back and check ROLE = ROLE 
    
    # Only instructor evaluations need to be made unique
    if role == ROLE.instructor.value:
        evals = getUniqueEvalList(evals)

    # get unique evaluations
    # evals = getUniqueEvalList(evals)

    # render view for viewEvaluations
    return render_template(
        "viewEvaluationsList.html", 
        evals=evals, 
        userID=userID, 
        role=role, 
        ROLE=ROLE,
        name = name,
        closedEvals=closedEvals,
        globalRole = role
        )

@app.route("/view-dept-section/<userID>/<evalID>", strict_slashes=False)
def viewDeptSection(userID, evalID):
    """Display students who submitted evaluations for a section."""

    role = getUserRole(userID)

    if role != ROLE.deptChair.value:
        return "You are not authorized to view this page.", 403

    submissions = getDeptSectionSubmissions(userID, evalID)
    evaluation = getEvaluationFormByID(evalID) # pull the evaluation 
    courseID = evaluation[0]["courseID"] # get the course ID of that evlauation 
    closedEvals = getClosedEvals()

    return render_template(
        "viewDeptSection.html",
        courseID=courseID,
        courseName=getCourseName(courseID), # get the course name of that course ID 
        submissions=submissions,
        userID=userID,
        evalID=evalID,
        closedEvals=closedEvals,
        globalRole = role
    )

@app.route("/view-evals/<userID>/<evalID>", defaults={"studentID": ""}, strict_slashes=False,  methods=["POST"])
@app.route("/view-evals/<userID>/<studentID>/<evalID>", strict_slashes=False)
def viewEvaluation(studentID, evalID, userID):
    """Route for viewing evaluation responses."""
    role = getUserRole(userID)

    # save studentID from hidden form input to session
    if request.method == 'POST':
        session["studentID"] = request.form.get("studentID")

    # check if evaluation is closed
    if isClosed := isClosedEval(evalID):
        studentID = session.get("studentID")

    # Check if the user logged in has access to the form being viewed; if not, then the information is not presented to the user. Can either be the student themself, the instructor, or dept. chair related to the evaluation form.
    relatedView = True
    if studentID != "" and userID != studentID:
        creatorAndChairAndIns = getEvaluationInstructorAndChair(studentID, evalID)
        if isinstance(creatorAndChairAndIns, str):
            return render_template(
                "viewEvaluation.html", 
                evalID=evalID,
                studentID=studentID,
                userID=userID, 
                msg=creatorAndChairAndIns,
                relatedView = relatedView,
                globalRole = role
            )
        if (
            userID != creatorAndChairAndIns["creator"] 
            and userID != creatorAndChairAndIns["chair"] 
            and userID != creatorAndChairAndIns["instructor"]
        ):
            relatedView = False
            return render_template(
                "viewEvaluation.html", 
                evalID=evalID,
                studentID=studentID,
                userID=userID, 
                relatedView = relatedView,
                globalRole = role
            )

    # Want to ensure this new form shows even when not filled in 
    # Retrieve info based on ID for dept chair 
    if role == ROLE.deptChair.value: 
        eval = getEvaluationFormByID(evalID)
    else: 
        eval = getSpecEval(evalID, studentID)
    
    # Check if eval info was retrieved
    if isinstance(eval, str):
        # render view for viewEvaluations with error message
        return render_template(
            "viewEvaluation.html", 
            msg=eval,
            evalID=evalID,
            studentID=studentID,
            userID=userID, 
            role=role, 
            ROLE=ROLE,
            isClosed=isClosed,
            relatedView = relatedView,
            globalRole = role
            )

    # get course values
    courseID = eval[0]["courseID"]
    courseName = getCourseName(courseID)

    # Note: Department chair does not have student response timestamps
    if role == ROLE.deptChair.value:
        return render_template(
            "completeEvaluation.html",
            questions=eval, # want to grab from viewEvaluationFormByID
            responses=[], #ensure no responses are displayed
            pasteDue=False,
            isDeptChair=True,
            courseID=courseID,
            courseName=courseName, 
            evalID=evalID,
            userID=userID,
            isClosed=isClosed,
            globalRole = role
        )

    created_at=next( (field["created_at"] for field in eval if field["created_at"] is not None),
        None )
    
    # get created timestamp
    created_at=eval[0]["created_at"]

    # Get latest modified timestamp
    if [field["last_modified"] for field in eval if field["last_modified"]]:
        last_modified=max([field["last_modified"] for field in eval if field["last_modified"] is not None])
    else: 
        last_modified = created_at

    # Render view for viewEvaluations
    return render_template(
        "viewEvaluation.html", 
        eval=eval,
        last_modified=last_modified,
        created_at=created_at,
        evalID=evalID,
        studentID=studentID,
        userID=userID, 
        courseID=courseID,
        courseName=courseName, 
        role=role,
        ROLE=ROLE,
        isClosed=isClosed,
        relatedView = relatedView,
        globalRole = role
        )

@app.route("/<userID>/view-roster/<courseID>/<secID>/<term>")
def viewRoster(userID, courseID, secID, term):
    """Route for viewing class roster."""
    role = getUserRole(userID)

    # get course name
    course = getCourseName(courseID)
    courseDept = getCourseDept(courseID)
    secID = f"{int(secID):03d}"
    courseID = f"{int(courseID):03d}"

    # check if user can view roster
    if userID not in canViewRoster(courseID, secID, term):
        msg = (
            "Sorry looks like you do not have access to this roster.<br>"
            "Please try looking at a roster you have access to.<br>"
            "You can find rosters you have access to in "
            '"'
            f'<a href="{url_for("viewCourseList", userID=userID)}">'
            "VIEW COURSE LIST</a>"
            '"'
        )
        return render_template(
            "viewRoster.html", 
            userID = userID,
            msg = msg,
            courseID = courseID,
            secID = secID,
            term = term,
            course = course,
            courseDept = courseDept,
            globalRole = role
            )

    # get the roster
    roster = getRoster(secID, courseID, term)

    # check if roster returned error message
    if isinstance(roster, str):
        return render_template(
            "viewRoster.html",
            userID = userID,
            msg = roster,
            courseID = courseID,
            secID = secID,
            term = term,
            course = course,
            globalRole = role
        )
    # 03d will make it so the secID is 3 digits: ex- 50 to 050
    evalID = f"{getCourseDept(courseID)}-{int(courseID):03d}-{int(secID):03d}-{term}"
    
    # get list of closed evaluation IDs
    closedEvals = getClosedEvals()

    # render view of class roster
    return render_template(
        "viewRoster.html",
        roster = roster,
        courseID = courseID,
        secID = secID,
        term = term,
        evalID = evalID,
        userID = userID,
        course = course,
        closedEvals = closedEvals,
        courseDept = courseDept,
        globalRole = role
    )

@app.route("/<userID>/view-courses", strict_slashes=False)
def viewCourseList(userID):
    """Route for viewing courses associated with a specific user."""

    # get user name
    name = getUserNameFromId(userID)

    # check user type
    role = getUserRole(userID)

    if role == ROLE.instructor.value:
        # get course list info
        courses = getCourseListInstructor(userID)
    elif role == ROLE.student.value:
        # get course list info
        courses = getCourseListStudent(userID)
    elif role == ROLE.deptChair.value:
        # get course list info
        courses = getCourseListDeptChair(userID)
    else:
        # render view for error
        return render_template(
            "error.html", 
            msg = ("That's weird. You have no role. " 
            "OR you're a school admin and that access "
            "is under construction."),
            userID = userID,
            globalRole = role
            )

    # check if courses returned error message 
    if isinstance(courses, str):
        # render view for courseList with error msg
        return render_template(
            "courseList.html",  
            userID=userID,
            msg=courses,
            name=name,
            globalRole = role
            )
    
    return render_template(
        "courseList.html", 
        courses=courses,
        name=name, 
        userID=userID,
        role=role,
        globalRole = role
    )

@app.route("/<userID>/export/csv/<courseID>-<secID>-<term>/", strict_slashes=False)
def exportCSV(userID, courseID, secID, term):
    """export evaluation information to zip file with CSVs."""
    output, filename = exportCSVCourse(courseID, secID, term)

    return send_file(
        output,
        as_attachment=True,
        download_name=filename,
        mimetype='application/zip'
    )

@app.route("/<userID>/export/xlsx/<courseID>-<secID>-<term>/", strict_slashes=False)
def exportXlsx(userID, courseID, secID, term):
    """export evaluation information to an excel file."""
    output, filename = exportXlsxCourse(courseID, secID, term)

    return send_file(
        output,
        as_attachment=True,
        download_name=filename,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

@app.route("/<userID>/create-evaluation", methods=["GET", "POST"])
def createEvaluationForm(userID):
    role = getUserRole(userID)

    # check if user is a department chair
    if role != ROLE.deptChair.value:
        return render_template("error.html", msg="Access denied.", globalRole = role)

    # get courses for the department chair
    courses = getCourseListDeptChair(userID)

    if request.method == "POST":
        creator = userID

        # get selected course information
        selectedSection = request.form["section"]
        courseID, secID, term = selectedSection.split("|")

        # get selected required questions
        requiredQuestions = request.form.getlist("requireResponse")

        # generate evaluation ID
        evalID = f"{getCourseDept(courseID)}-{int(courseID):03d}-{int(secID):03d}-{term}"

        # get custom evaluation name (if applicable)
        customName = request.form["customName"]

        # get evaluation deadline
        deadline = request.form["deadline"]

        # get if evaluation is closed (anonymous) or open 

        anon = "Closed" if "anonymousForm" in request.form else "Open"

        if deadline == "":
            deadline = None

        # try to create evaluation
        result = createEvaluation(
            evalID, 
            creator, 
            secID, 
            courseID, 
            term, 
            customName, 
            deadline, 
            requiredQuestions,
            anon
        )

        # creation failed
        if result != evalID:
            return render_template(
            "createEvaluation.html",
            userID=userID,
            courses=courses,
            msg=result,
            selectedSection=selectedSection,
            customName=customName,
            deadline=deadline, 
            globalRole=role,
            standardQuestions=standardQuestions
        )

        # renew with newly created eval (WOO!)
        courses = getCourseListDeptChair(userID)

        # creation success
        return render_template(
            "createEvaluation.html", 
            userID=userID,
            courses=courses,
            success="Evaluation was successfully created with the 10 standard questions!",
            globalRole=role,
            standardQuestions=standardQuestions
        )

    # if dept chair has no courses 
    if isinstance(courses, str):
        return render_template(
            "createEvaluation.html",
            userID=userID,
            nocourses=courses,
            )
    
    # handle GET requests 
    return render_template(
        "createEvaluation.html",
        userID=userID,
        courses=courses,
        globalRole = role,
        standardQuestions=standardQuestions)

# Run the page to add the user
@app.route("/users", methods=["POST"])
def add_user(): 

    data = request.get_json()
    if not data: 
        return jsonify({"error":"Invvalid request"}, 400)

    userID= data.get("userID")
    firstName = data.get("firstName")
    lastName = data.get("lastName")
    email = data.get("email")
    role = data.get("role")

    # Check that all fields are completed
    if not all([userID, firstName, lastName, email, role]):
        return jsonify({"error": "All fields must be completed"}), 400

    # Validate user ID length
    if len(userID) > 6:
        return jsonify({"error": "User ID cannot exceed 6 characters"}), 400

    # Validate name lengths
    if len(firstName) > 45 or len(lastName) > 45:
        return jsonify({"error": "Names cannot exceed 45 characters"}), 400

    # Validate email length and format
    if len(email) > 254 or not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        return jsonify({"error": "Invalid email"}), 400

    # Validate role using the ROLE enum
    valid_roles = [r.value for r in ROLE]

    if role not in valid_roles:
        return jsonify({"error": "Invalid role"}), 400

    try:
        createUser(userID, firstName, lastName, email, role)
        return jsonify({"message": "User was successfully created"}), 201

    # If duplicate user ID or email
    except IntegrityError as e:
        return jsonify({"error": 
            "A user with this ID or email already exists"}), 409

        raise

# adding flask route for creating user form page 
@app.route("/<userID>/create-user", methods=["GET", "POST"])
def createUserForm(userID):

    role = getUserRole(userID)
    departments = getDepartments()

    # Check if user is a school administrator
    if role != ROLE.schoolAdmin.value:
        return render_template("error.html", msg="Access denied.", globalRole=role)

    if request.method == "POST":

        # Get user information from the form
        firstName = request.form["firstName"]
        lastName = request.form["lastName"]
        newRole = request.form["role"]
        deptID = request.form.get("deptID") or None

        # want the email to autogenerate so keeps the same email format
        email = firstName.lower() + "." + lastName.lower() + "@example.com"

        # Try to create the user
        try:
            # want this autogenerated to keep same ID format 
            newUserID = generateUserID(lastName) 
            createUser(newUserID, firstName, lastName, email, newRole, deptID)

            return render_template(
                "createUser.html",
                userID=userID,
                success="User was successfully created!",
                globalRole=role, 
                departments=departments
            )

        except IntegrityError as e:
            print("DATABASE ERROR:", e)
            return render_template(
                "createUser.html",
                userID=userID,
                msg="A user with this ID or email already exists.",
                globalRole=role, 
                departments=departments
            )

    # Handle GET requests
    return render_template(
        "createUser.html",
        userID=userID,
        globalRole=role, 
        departments=departments
    )

# Instructor view for course evaluation summaries
@app.route("/<userID>/summarize")
def summarize(userID):
    role = getUserRole(userID)
    relatedView = True
    dataExists = True

    # Only proceed with logic if user accessing the webpage is an instructor/deptChair
    if role != ROLE.instructor.value and role != ROLE.deptChair.value:
        relatedView = False
        return render_template("summarize.html", userID = userID, relatedView = relatedView, globalRole = role)

    # We get all the field titles & prepare the min, max, avg, & mode columns for numerical data.
    fieldData = getInstructorEvaluationFormFields(userID) # gets the fieldData
    if isinstance(fieldData, str):
        dataExists = False
        return render_template("summarize.html", userID = userID, dataExists = dataExists, relatedView = relatedView, globalRole = role)
    for field in fieldData:
        field["responses"] = []
        if field["fieldType"] == "int":
            field["min"] = 999
            field["max"] = 0
            field["avg"] = 0
            field["mode"] = 0

    # Student responses
    responseData = getEvaluationFormResponses(userID)
    if isinstance(responseData, str):
        return render_template("summarize.html", userID = userID, dataExists = dataExists, relatedView = relatedView, globalRole = role)

    # compile the data from responseData into fieldData, joining them based on matching titles
    # We need to see what response aligns with what field title
    for response in responseData:
        for field in fieldData:
            if response["title"] == field["title"]:
                tempJSON = {}
                tempJSON["evalID"] = response["evalID"]
                tempJSON["response"] = response["response"]
                if field["fieldType"] == "int": # If it's an int field, we can prepare the statistics
                    try: # Handles if int field has non-numerical data
                        tempJSON["response"] = int(tempJSON["response"])
                        if tempJSON["response"] < field["min"]:
                            field["min"] = tempJSON["response"]
                        if tempJSON["response"] > field["max"]:
                            field["max"] = tempJSON["response"]
                    except:
                        tempJSON["response"] = response["response"]
                field["responses"].append(tempJSON)

    # If it's an int field, we can prepare the statistics
    for field in fieldData:
        if field["fieldType"] == "int":
            total = 0
            values = []
            errorBuffer = 0 # If one of our entries for a title has non-numerical data, we don't include it in calculations for statistics.
            for entry in field["responses"]:
                if isinstance(entry["response"], int):
                    total += entry["response"]
                    values.append(entry["response"])
                else:
                    errorBuffer += 1
            responseAmount = len(field["responses"])-errorBuffer
            if responseAmount > 0: # To prevent divide by zero error.
                field["avg"] = total/responseAmount
                field["mode"] = mode(values)
            else:
                field["avg"] = "Unable to calculate; data issue."
                field["mode"] = "Unable to calculate; data issue."
                field["min"] = "Unable to calculate; data issue."
                field["max"] = "Unable to calculate; data issue."
                field["mode"] = "Unable to calculate; data issue."

    return render_template("summarize.html", userID = userID, fieldData = fieldData, dataExists = dataExists, relatedView = relatedView, globalRole = role)

@app.route("/<userID>/enroll-student", methods=["GET", "POST"], strict_slashes=False)
def enrollStudent(userID):
    """Route for enrolling students in a course section."""

    # Get user role
    role = getUserRole(userID)

    # Only school administrators can enroll students
    if role != ROLE.schoolAdmin.value:
        return render_template(
            "error.html",
            msg="You do not have permission to enroll students.",
            userID=userID,
            globalRole=role
        )

    # initialize the message
    msg = None

    # Handle form submission
    if request.method == "POST":
        studentID = request.form.get("studentID")
        section = request.form.get("section")

        courseID, secID, term = section.split(",")
        result = enrollUser(studentID, int(courseID), int(secID), term)

        if result:
            msg = "Student successfully enrolled!"
        else:
            msg = "Student is already enrolled in this course section."
    
    # Get all students and available course sections
    students = getAllStudents()
    sections = getAllSections()
    enrollments = getStudentEnrollments() # easy call for courses a user from student table is enrolled in 

    # Display the enrollment form
    return render_template(
        "enrollStudent.html",
        students=students,
        sections=sections,
        enrollments=enrollments,
        userID=userID,
        globalRole=role, 
        msg=msg
    )

@app.route("/<userID>/remove-student", methods=["GET", "POST"], strict_slashes=False)
def removeStudent(userID):
    """Route for removing students from a course section."""

    # Get user role
    role = getUserRole(userID)

    # Only school administrators can remove students
    if role != ROLE.schoolAdmin.value:
        return render_template(
            "error.html",
            msg="You do not have permission to remove students.",
            userID=userID,
            globalRole=role
        )

    # Initialize the message
    msg = None

    # Handle form submission
    if request.method == "POST":
        enrollID = request.form.get("enrollID")

        result = removeStudentEnrollment(int(enrollID))

        if result:
            msg = "Student successfully removed from the course."

    # Get all students and active enrollments
    students = getAllStudents()
    studentEnrollments = getAllActiveEnrollments()

    # Display the removal form
    return render_template(
        "removeStudent.html",
        students=students,
        studentEnrollments=studentEnrollments,
        userID=userID,
        globalRole=role,
        msg=msg
    )

# Initializes our app
if __name__ == "__main__": 
    app.run(debug=True, use_reloader=False, port=PORT)

'''
I believe y'all just need to run the following in the terminal of your cloned repository to access the virtual environment: 
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    python app.py 
'''
