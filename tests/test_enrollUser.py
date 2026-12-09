from database import enrollUser


class Test_enrollUser:
    """
        Tests for enrollUser. -Faith 
    """

    def test_student_not_enrolled(self):
        """Test that a student who is not enrolled can be enrolled."""
        result = enrollUser("KAH001", 530, 1, "F26")
        assert result == True

    def test_student_already_enrolled(self):
        """Test that a student who is already enrolled is identified."""
        result = enrollUser("STY001", 530, 50, "F26")
        assert result == False