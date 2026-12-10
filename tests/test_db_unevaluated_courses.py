# Tests for getUnevaluatedStudentCourses were all written by Hugo.
from database import getUnevaluatedStudentCourses


# Tests the function getUserNameFromId.
class Test_getUnevaluatedStudentCourses:
    testValidId = "STU404" # present in database
    testNonexistantId = "STU999" # not present in database
    testBadFormatId = "xxxxXX" # 6 characters, but improperly formatted
    testShortId = "INS00" # 5 characters
    testLongId = "DEP0011" # 7 characters
    testEmptyId = "" # empty
    testNonStudentId = "ADM001" # non-student ID
    testStudentNoCourses = "MAR002" # valid student, no courses

    def test_validId(self):
        """Check that the function returns the array of dictionaries [{'courseID': 428,'secID': 1,'term': 'S27','name': 'Quantum Mechanics',},{'courseID': 156,'secID': 1,'term': 'F26','name': 'Discrete Structures',},]."""
        assert getUnevaluatedStudentCourses(self.testValidId) == [{'courseID': 428,'secID': 1,'term': 'S27','name': 'Quantum Mechanics',},{'courseID': 156,'secID': 1,'term': 'F26','name': 'Discrete Structures',},]

    def test_NonexistantId(self):
        """Check that the function returns that no courses were found for the student."""
        assert getUnevaluatedStudentCourses(self.testNonexistantId) == "No courses found for student."

    def test_BadFormatId(self):
        """Check that the function returns that no courses were found for the student."""
        assert getUnevaluatedStudentCourses(self.testBadFormatId) == "No courses found for student."

    def test_ShortId(self):
        """Check that the function returns that no courses were found for the student."""
        assert getUnevaluatedStudentCourses(self.testShortId) == "No courses found for student."

    def test_LongId(self):
        """Check that the function returns that no courses were found for the student."""
        assert getUnevaluatedStudentCourses(self.testLongId) == "No courses found for student."

    def test_EmptyId(self):
        """Check that the function returns that no courses were found for the student."""
        assert getUnevaluatedStudentCourses(self.testEmptyId) == "No courses found for student."

    def test_NonStudentId(self):
        """Check that the function returns that no courses were found for the student."""
        assert getUnevaluatedStudentCourses(self.testNonStudentId) == "No courses found for student."

    def test_StudentNoCourses(self):
        """Check that the function returns that no courses were found for the student."""
        assert getUnevaluatedStudentCourses(self.testStudentNoCourses) == "No courses found for student."