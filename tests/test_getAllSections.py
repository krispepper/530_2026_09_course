from database import getAllSections


class Test_getAllSections:
    """Tests for getAllSections."""

    def test_getAllSections_returns_sections(self):
        """Test that course sections are retrieved."""

        result = getAllSections()

        assert isinstance(result, list)
        assert len(result) > 0

        assert "secID" in result[0]
        assert "courseID" in result[0]
        assert "term" in result[0]