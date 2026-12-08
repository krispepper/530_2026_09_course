# Tests for getUserNameFromId were all written by Hugo.
# Test used for M4 Unit Test assignment submission is test_validId; written by Hugo.
from database import getInstructorEvaluationFormFields, getEvaluationFormResponses


# Tests the function getUserNameFromId.
class Test_getUserNameFromId:
    testValidId = "ADM001" # present in database
    testNonexistantId = "STU999" # not present in database
    testBadFormatId = "xxxxXX" # 6 characters, but improperly formatted
    testShortId = "INS00" # 5 characters
    testLongId = "DEP0011" # 7 characters
    testEmptyId = "" # empty

    def test_validId(self):
        """Check that the function returns the dictionary {firstName:"Test",lastName:"Admin"}."""
        assert getUserNameFromId(self.testValidId) == {"firstName": "Test", "lastName": "Admin"}

    def test_NonexistantId(self):
        """Check that the function returns an error msg for a userID that does not exist."""
        assert getUserNameFromId(self.testNonexistantId) == f"User not found with userID of: '{self.testNonexistantId}'."

    def test_BadFormatId(self):
        """Check that the function returns an error msg for an improperly formatted userID."""
        assert getUserNameFromId(self.testBadFormatId) == f"User not found with userID of: '{self.testBadFormatId}'."

    def test_ShortId(self):
        """Check that the function returns an error msg for a userID that is too short."""
        assert getUserNameFromId(self.testShortId) == f"User not found with userID of: '{self.testShortId}'."

    def test_LongId(self):
        """Check that the function returns an error msg for a userID that is too long."""
        assert getUserNameFromId(self.testLongId) == f"User not found with userID of: '{self.testLongId}'."

    def test_EmptyId(self):
        """Check that the function returns an error msg for an empty userID."""
        assert getUserNameFromId(self.testEmptyId) == f"User not found with userID of: '{self.testEmptyId}'."

# test getEvaluationInstructorAndChair was added on 11/30 during M6, 
class Test_getEvaluationInstructorAndChair:
    # student testing variables
    testValidStudentId = "STU404" # present in database
    testNonexistantStudentId = "STU999" # not present in database
    testBadFormatStudentId = "xxxxXX" # 6 characters, but improperly formatted
    testShortStudentId = "STU00" # 5 characters
    testLongStudentId = "STU4044" # 7 characters
    testEmptyStudentId = "" # empty

    # evalId testing variables
    testValidEvalId = "CSC-530-050-f26" # present in database
    testNonexistantEvalId = "CSC-999-999-F99" # not present in database
    testBadFormatEvalId = "abc123abc123---" # 15 characters, but improperly formatted
    testEmptyEvalId = "" # empty
    testValidEvalId2 = "CSC-190-1-F26"

    # studentId - evalId combination tests

    def test_AllValid(self):
        """Check that the function returns the dictionary {"creator": "PEP001", "chair": "LEU001"}."""
        assert getEvaluationInstructorAndChair(self.testValidStudentId, self. testValidEvalId) == {"creator": "PEP001", "chair": "LEU001", "instructor": "PEP001"}

    def test_NonRelatedAllValid(self):
        """Check that the function returns that the data does not exist when both the studentId and the evalId are valid, but are not related."""
        assert getEvaluationInstructorAndChair(self.testValidStudentId, self. testValidEvalId2) == "Data not found."

    # studentId tests; evalId is always correct in these

    def test_NonexistantStudentId(self):
        """Check that the function returns that the data does not exist when the studentId does not exist."""
        assert getEvaluationInstructorAndChair(self.testNonexistantStudentId, self. testValidEvalId) == "Data not found."

    def test_BadFormatStudentId(self):
        """Check that the function returns that the data does not exist when the studentId has a bad format."""
        assert getEvaluationInstructorAndChair(self.testBadFormatStudentId, self. testValidEvalId) == "Data not found."

    def test_ShortStudentId(self):
        """Check that the function returns that the data does not exist when the studentId is too short."""
        assert getEvaluationInstructorAndChair(self.testShortStudentId, self. testValidEvalId) == "Data not found."

    def test_LongStudentId(self):
        """Check that the function returns that the data does not exist when the studentId is too long."""
        assert getEvaluationInstructorAndChair(self.testLongStudentId, self. testValidEvalId) == "Data not found."

    def test_EmptyStudentId(self):
        """Check that the function returns that the data does not exist when the studentId is empty."""
        assert getEvaluationInstructorAndChair(self.testEmptyStudentId, self. testValidEvalId) == "Data not found."

    # evalId tests; studentId is always correct in these

    def test_NonexistantEvalId(self):
        """Check that the function returns that the data does not exist when the evalId does not exist."""
        assert getEvaluationInstructorAndChair(self.testValidStudentId, self. testNonexistantEvalId) == "Data not found."

    def test_BadFormatEvalId(self):
        """Check that the function returns that the data does not exist when the evalId has a bad format."""
        assert getEvaluationInstructorAndChair(self.testValidStudentId, self. testBadFormatEvalId) == "Data not found."

    def test_EmptyEvalId(self):
        """Check that the function returns that the data does not exist when the evalId is empty."""
        assert getEvaluationInstructorAndChair(self.testValidStudentId, self. testEmptyEvalId) == "Data not found."