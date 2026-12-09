
from database import saveEvalResponse, saveEvalStatus, getEvalStatus, getEvalResponses

# Tests for the Save and Resume Branch 
class Test_EvaluationSaveResume:
    """
        Tests for saving and resuming student evaluations. - Faith 
    """

    def test_saveEvalResponse_success(self):
        """Test that a response can be saved."""

        result = saveEvalResponse("STY001", 4, "CSC-530-050-f26", 1, "Good course")
        assert result == "Response saved successfully."


    def test_saveEvalResponse_update(self):
        """Test that an existing response can be updated."""

        result = saveEvalResponse("STY001", 4, "CSC-530-050-f26", 1, "Updated response")
        assert result == "Response saved successfully."


    def test_saveEvalStatus_success(self):
        """Test that an evaluation status can be saved."""

        saveEvalStatus(4, "CSC-530-050-f26", "In Progress")
        assert getEvalStatus(4, "CSC-530-050-f26") == "In Progress"


    def test_getEvalStatus_notStarted(self):
        """Test that an evaluation without a saved status returns Not Started."""

        assert getEvalStatus(3, "CSC-530-050-f26") == "Not Started"


    def test_getEvalResponses_success(self):
        """Test that saved evaluation responses can be retrieved."""

        responses = getEvalResponses(4, "CSC-530-050-f26")
        assert len(responses) > 0
        assert responses[0]["fieldID"] == 1