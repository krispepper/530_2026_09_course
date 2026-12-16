from database import saveEvalResponse, getEvalResponses


class Test_modificationDate:
    """
        Tests for evaluation response modification timestamps. --Faith 
    """

    def test_updateResponse(self):
        """Test that updating a response changes its timestamp."""
        studentID = "STY001"
        enrollID = 4
        evalID = "CSC-530-050-f26"
        fieldID = 1

        saveEvalResponse(studentID, enrollID, evalID, fieldID, "Original response")
        original = getEvalResponses(enrollID, evalID)

        saveEvalResponse(studentID, enrollID, evalID, fieldID, "Updated response")
        updated = getEvalResponses(enrollID, evalID)

        originalTimestamp = next(r["last_modified"] for r in original if r["fieldID"] == fieldID)
        updatedTimestamp = next(r["last_modified"] for r in updated if r["fieldID"] == fieldID)

        assert updatedTimestamp >= originalTimestamp

    def test_unchangedResponse(self):
        """Test that an unchanged response retains its timestamp."""
        studentID = "STY001"
        enrollID = 4
        evalID = "CSC-530-050-f26"

        responses = getEvalResponses(enrollID, evalID)
        originalTimestamp = next( r["last_modified"] for r in responses if r["fieldID"] == 2 )
        saveEvalResponse(studentID, enrollID, evalID, 1, "Updated response")

        updatedResponses = getEvalResponses(enrollID, evalID)
        updatedTimestamp = next( r["last_modified"] for r in updatedResponses if r["fieldID"] == 2 )

        assert updatedTimestamp == originalTimestamp