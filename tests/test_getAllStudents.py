from database import getAllStudents


class Test_getAllStudents:
    """Tests for getAllStudents."""

    def test_getAllStudents_returns_students(self):
        """Test that all returned users are students."""

        result = getAllStudents()

        assert isinstance(result, list)
        assert len(result) > 0

        for student in result:
            assert student["userID"] is not None
            assert student["firstName"] is not None
            assert student["lastName"] is not None