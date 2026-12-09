from database import getDB, generateEnrollmentID, removeStudentEnrollment


class Test_removeStudentEnrollment:
    """
    Tests for removeStudentEnrollment. - Faith
    """

    def setup_method(self):
        """Create a test enrollment before each test."""

        self.enrollID = generateEnrollmentID()

        enrollDB = getDB()
        cursor = enrollDB.cursor()

        cursor.execute("""
            INSERT INTO enrollment (enrollID, studentID, courseID, secID, term)
            VALUES (%s, %s, %s, %s, %s);
        """, (self.enrollID, "KAH001", 530, 51, "F26"))

        enrollDB.commit()
        cursor.close()
        enrollDB.close()

    def teardown_method(self):
        """Clean up the test enrollment after each test."""

        enrollDB = getDB()
        cursor = enrollDB.cursor()

        cursor.execute("""
            DELETE FROM enrollment WHERE enrollID = %s;
        """, (self.enrollID,))

        enrollDB.commit()
        cursor.close()
        enrollDB.close()

    def test_removeStudentEnrollment_success(self):
        """Test that a student's enrollment can be successfully removed."""

        result = removeStudentEnrollment(self.enrollID)

        assert result == True

    def test_removeStudentEnrollment_inactive(self):
        """Test that a removed student's enrollment is marked inactive."""

        removeStudentEnrollment(self.enrollID)

        enrollDB = getDB()
        cursor = enrollDB.cursor()

        cursor.execute("""
            SELECT status FROM enrollment WHERE enrollID = %s;
        """, (self.enrollID,))

        enrollment = cursor.fetchone()

        assert enrollment is not None
        assert enrollment[0] == "Inactive"

        cursor.close()
        enrollDB.close()

    def test_removeStudentEnrollment_removedAt(self):
        """Test that the removal date and time are recorded."""

        removeStudentEnrollment(self.enrollID)

        enrollDB = getDB()
        cursor = enrollDB.cursor()

        cursor.execute("""
            SELECT removed_at FROM enrollment WHERE enrollID = %s;
        """, (self.enrollID,))

        enrollment = cursor.fetchone()

        assert enrollment is not None
        assert enrollment[0] is not None

        cursor.close()
        enrollDB.close()
