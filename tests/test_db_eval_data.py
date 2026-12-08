# Tests for getUserNameFromId were all written by Hugo on December 8, 2026.
from database import getInstructorEvaluationFormFields, getEvaluationFormResponses

# Tests the function getUserNameFromId.
class Test_getInstructorEvaluationFormFields:
    testValidId = "PEP001" # present in database
    testNonexistantId = "ABC999" # not present in database
    testShortId = "PEP00" # 5 characters
    testLongId = "PEP0001" # 7 characters
    testEmptyId = "" # empty
    testValidIdNoClasses = "FOE001" # valid instructor, but no classes
    testDeptChair = "WRI001" # dept. chair but acts as instructor with courses
    testNoResponses = "CHA001" # courses, but no evaluations completed
    testWrongRole = "STU404" # student account

    def test_validId(self):
        """Check that the function returns an array of dictionaries containing the title, fieldType, and options across all of the instructor's courses."""
        assert getInstructorEvaluationFormFields(self.testValidId) == [{'title': 'The instructor presents the subject matter in a clear and understandable way.', 'fieldType': 'int', 'options': '1,2,3,4,5,NA'}, {'title': 'The instructor uses class time effectively and efficiently.', 'fieldType': 'int', 'options': '1,2,3,4,5,NA'}, {'title': 'The instructor creates an atmosphere that encourages questions and discussion.', 'fieldType': 'int', 'options': '1,2,3,4,5,NA'}, {'title': 'The instructor treats students with respect.', 'fieldType': 'int', 'options': '1,2,3,4,5,NA'}, {'title': 'Exams and assignments are well connected to course objectives.', 'fieldType': 'int', 'options': '1,2,3,4,5,NA'}, {'title': 'Assigned materials are relevant to class.', 'fieldType': 'int', 'options': '1,2,3,4,5,NA'}, {'title': 'I would recommend this course to other students.', 'fieldType': 'int', 'options': '1,2,3,4,5,NA'}, {'title': 'This course has improved my critical thinking skills.', 'fieldType': 'int', 'options': '1,2,3,4,5,NA'}, {'title': 'What did you like most about this course?', 'fieldType': 'shortText', 'options': None}, {'title': 'What suggestions do you have for improving this course?', 'fieldType': 'shortText', 'options': None}]

    def test_NonexistantId(self):
        """Check that the function returns a message saying that no form field data was found."""
        assert getInstructorEvaluationFormFields(self.testNonexistantId) == "No evaluation form field data was found."

    def test_ShortId(self):
        """Check that the function returns a message saying that no form field data was found."""
        assert getInstructorEvaluationFormFields(self.testShortId) == "No evaluation form field data was found."

    def test_LongId(self):
        """Check that the function returns a message saying that no form field data was found."""
        assert getInstructorEvaluationFormFields(self.testLongId) == "No evaluation form field data was found."

    def test_EmptyId(self):
        """Check that the function returns a message saying that no form field data was found."""
        assert getInstructorEvaluationFormFields(self.testEmptyId) == "No evaluation form field data was found."

    def test_ValidIdNoClasses(self):
        """Check that the function returns a message saying that no form field data was found."""
        assert getInstructorEvaluationFormFields(self.testValidIdNoClasses) == "No evaluation form field data was found."

    def test_DeptChair(self):
        """Check that the function returns an array containing the department chair who is acting as an instructor's associated field form titles, along with the field type & options for those field titles."""
        assert getInstructorEvaluationFormFields(self.testDeptChair) == [{'title': 'Course Rating', 'fieldType': 'int', 'options': None}, {'title': 'Would you recommend this course?', 'fieldType': 'shortText', 'options': None}]

    def test_NoResponses(self):
        """Check that the function returns a message saying that no form field data was found."""
        assert getInstructorEvaluationFormFields(self.testNoResponses) == "No evaluation form field data was found."

    def test_wrongRole(self):
        """Check that the function returns a message saying that no form field data was found."""
        assert getInstructorEvaluationFormFields(self.testWrongRole) == "No evaluation form field data was found."

# test getEvaluationInstructorAndChair was added on 11/30 during M6, 
class Test_getEvaluationFormResponses:
    testValidId = "PEP001" # present in database
    testNonexistantId = "ABC999" # not present in database
    testShortId = "PEP00" # 5 characters
    testLongId = "PEP0001" # 7 characters
    testEmptyId = "" # empty
    testValidIdNoClasses = "FOE001" # valid instructor, but no classes
    testDeptChair = "WRI001" # dept. chair but acts as instructor with courses
    testNoResponses = "CHA001" # courses, but no evaluations completed
    testWrongRole = "STU404" # student account

    def test_validId(self):
        """Check that the function returns an array of dictionaries containing the title, fieldType, and options across all of the instructor's courses."""
        assert getEvaluationFormResponses(self.testValidId) == [{'title': 'The instructor presents the subject matter in a clear and understandable way.', 'evalID': 'CSC-530-51-F26', 'fieldID': 1, 'response': '1'}, {'title': 'The instructor uses class time effectively and efficiently.', 'evalID': 'CSC-530-51-F26', 'fieldID': 2, 'response': '2'}, {'title': 'The instructor creates an atmosphere that encourages questions and discussion.', 'evalID': 'CSC-530-51-F26', 'fieldID': 3, 'response': '3'}, {'title': 'The instructor treats students with respect.', 'evalID': 'CSC-530-51-F26', 'fieldID': 4, 'response': '4'}, {'title': 'Exams and assignments are well connected to course objectives.', 'evalID': 'CSC-530-51-F26', 'fieldID': 5, 'response': '5'}, {'title': 'Assigned materials are relevant to class.', 'evalID': 'CSC-530-51-F26', 'fieldID': 6, 'response': '6'}, {'title': 'I would recommend this course to other students.', 'evalID': 'CSC-530-51-F26', 'fieldID': 7, 'response': '7'}, {'title': 'This course has improved my critical thinking skills.', 'evalID': 'CSC-530-51-F26', 'fieldID': 8, 'response': '8'}, {'title': 'What did you like most about this course?', 'evalID': 'CSC-530-51-F26', 'fieldID': 9, 'response': '9'}, {'title': 'What suggestions do you have for improving this course?', 'evalID': 'CSC-530-51-F26', 'fieldID': 10, 'response': '10'}, {'title': 'The instructor presents the subject matter in a clear and understandable way.', 'evalID': 'CSC-678-1-F26', 'fieldID': 1, 'response': '5'}, {'title': 'The instructor uses class time effectively and efficiently.', 'evalID': 'CSC-678-1-F26', 'fieldID': 2, 'response': '5'}, {'title': 'The instructor creates an atmosphere that encourages questions and discussion.', 'evalID': 'CSC-678-1-F26', 'fieldID': 3, 'response': '5'}, {'title': 'The instructor treats students with respect.', 'evalID': 'CSC-678-1-F26', 'fieldID': 4, 'response': '5'}, {'title': 'Exams and assignments are well connected to course objectives.', 'evalID': 'CSC-678-1-F26', 'fieldID': 5, 'response': '4'}, {'title': 'Assigned materials are relevant to class.', 'evalID': 'CSC-678-1-F26', 'fieldID': 6, 'response': '4'}, {'title': 'I would recommend this course to other students.', 'evalID': 'CSC-678-1-F26', 'fieldID': 7, 'response': '5'}, {'title': 'This course has improved my critical thinking skills.', 'evalID': 'CSC-678-1-F26', 'fieldID': 8, 'response': '5'}, {'title': 'What did you like most about this course?', 'evalID': 'CSC-678-1-F26', 'fieldID': 9, 'response': 'I enjoy testing thoroughly.'}, {'title': 'What suggestions do you have for improving this course?', 'evalID': 'CSC-678-1-F26', 'fieldID': 10, 'response': 'Make a 100000 question test'}]

    def test_NonexistantId(self):
        """Check that the function returns a message saying that no field responses were found."""
        assert getEvaluationFormResponses(self.testNonexistantId) == "No field responses were found."

    def test_ShortId(self):
        """Check that the function returns a message saying that no field responses were found."""
        assert getEvaluationFormResponses(self.testShortId) == "No field responses were found."

    def test_LongId(self):
        """Check that the function returns a message saying that no field responses were found."""
        assert getEvaluationFormResponses(self.testLongId) == "No field responses were found."

    def test_EmptyId(self):
        """Check that the function returns a message saying that no field responses were found."""
        assert getEvaluationFormResponses(self.testEmptyId) == "No field responses were found."

    def test_ValidIdNoClasses(self):
        """Check that the function returns a message saying that no field responses were found."""
        assert getEvaluationFormResponses(self.testValidIdNoClasses) == "No field responses were found."

    def test_DeptChair(self):
        """Check that the function returns an array containing the department chair who is acting as an instructor's associated field form titles, evaluation ID, the fieldID, and the student's response."""
        assert getEvaluationFormResponses(self.testDeptChair) == [{'title': 'Course Rating', 'evalID': 'PHY-428-001-S27', 'fieldID': 1, 'response': 'jrej'}, {'title': 'Course Rating', 'evalID': 'PHY-428-001-S27', 'fieldID': 1, 'response': '3'}, {'title': 'Course Rating', 'evalID': 'PHY-428-001-S27', 'fieldID': 1, 'response': '6'}, {'title': 'Would you recommend this course?', 'evalID': 'PHY-428-001-S27', 'fieldID': 2, 'response': 'fds,'}, {'title': 'Would you recommend this course?', 'evalID': 'PHY-428-001-S27', 'fieldID': 2, 'response': 'no'}, {'title': 'Would you recommend this course?', 'evalID': 'PHY-428-001-S27', 'fieldID': 2, 'response': 'maybe'}, {'title': 'Course Rating', 'evalID': 'PHY-428-001-S27', 'fieldID': 1, 'response': 'jrej'}, {'title': 'Course Rating', 'evalID': 'PHY-428-001-S27', 'fieldID': 1, 'response': '3'}, {'title': 'Course Rating', 'evalID': 'PHY-428-001-S27', 'fieldID': 1, 'response': '6'}, {'title': 'Would you recommend this course?', 'evalID': 'PHY-428-001-S27', 'fieldID': 2, 'response': 'fds,'}, {'title': 'Would you recommend this course?', 'evalID': 'PHY-428-001-S27', 'fieldID': 2, 'response': 'no'}, {'title': 'Would you recommend this course?', 'evalID': 'PHY-428-001-S27', 'fieldID': 2, 'response': 'maybe'}]

    def test_NoResponses(self):
        """Check that the function returns a message saying that no field responses were found."""
        assert getEvaluationFormResponses(self.testNoResponses) == "No field responses were found."

    def test_wrongRole(self):
        """Check that the function returns a message saying that no field responses were found."""
        assert getEvaluationFormResponses(self.testWrongRole) == "No field responses were found."