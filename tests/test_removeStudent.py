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

        cursor.execute(" DELETE FROM evalResponse WHERE enrollID = %s;", 
            (self.enrollID,))

        cursor.execute( "DELETE FROM evaluationStatus WHERE enrollID = %s;",
            (self.enrollID,) )

        cursor.execute("DELETE FROM enrollment WHERE enrollID = %s;",
            (self.enrollID,) )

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

    def test_removeStudentEnrollment_evaluations(self):
        """Test that unfinished evaluations are deleted and completed evaluations are preserved."""

        enrollDB = getDB()
        cursor = enrollDB.cursor()

        # Create evaluation status records
        evaluations = [
            (self.enrollID, "MTH-113-001-F26", "Not Started"),
            (self.enrollID, "MTH-114-001-F26", "In Progress"),
            (self.enrollID, "CSC-137-1-S27", "Completed")
        ]

        cursor.executemany(""" INSERT INTO evaluationStatus (enrollID, evalID, status)
            VALUES (%s, %s, %s);""", evaluations)

        # Create a response for each evaluation
        responses = [
            ("KAH001", "Test response", self.enrollID, 1, "MTH-113-001-F26"),
            ("KAH001", "Test response", self.enrollID, 1, "MTH-114-001-F26"),
            ("KAH001", "Test response", self.enrollID, 1, "CSC-137-1-S27")
        ]

        cursor.executemany(""" INSERT INTO evalResponse
            (studentID, response, created_at, enrollID, fieldID, evalID)
            VALUES (%s, %s, CURRENT_TIMESTAMP, %s, %s, %s); """, responses)

        enrollDB.commit()
        cursor.close()
        enrollDB.close()

        # Remove the student
        removeStudentEnrollment(self.enrollID)

        # Check remaining evaluation statuses
        enrollDB = getDB()
        cursor = enrollDB.cursor()

        cursor.execute(""" SELECT evalID, status FROM evaluationStatus
            WHERE enrollID = %s; """, (self.enrollID,))

        remainingEvaluations = cursor.fetchall()

        assert remainingEvaluations == [ ("CSC-137-1-S27", "Completed") ]

        # Check remaining responses
        cursor.execute(""" SELECT evalID FROM evalResponse
            WHERE enrollID = %s; """, (self.enrollID,))

        remainingResponses = cursor.fetchall()

        assert remainingResponses == [ ("CSC-137-1-S27",) ]

        cursor.close()
        enrollDB.close()