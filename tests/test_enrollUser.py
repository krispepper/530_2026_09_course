from database import enrollUser, generateEnrollmentID, getDB


class Test_enrollUser:
    """
        Tests for enrollUser. -Faith 
    """

    def test_student_not_enrolled(self):
        """Test that a student who is not enrolled can be enrolled."""
        result = enrollUser("KAH001", 530, 51, "F26")
        assert result == True

        # Verify that the enrollment was inserted
        enrollDB = getDB()
        cursor = enrollDB.cursor()

        query = """ SELECT * FROM enrollment WHERE studentID = %s AND courseID = %s
            AND secID = %s AND term = %s; """

        cursor.execute(query, ("KAH001", 530, 51, "F26"))
        enrollment = cursor.fetchone()

        assert enrollment is not None

        # Clean up the test enrollment (get rid of enrollment)
        cursor.execute(""" DELETE FROM enrollment WHERE studentID = %s AND courseID = %s
            AND secID = %s AND term = %s;""", ("KAH001", 530, 51, "F26"))

        enrollDB.commit()
        cursor.close()
        enrollDB.close()

    def test_student_already_enrolled(self):
        """Test that a student who is already enrolled is identified."""
        result = enrollUser("STY001", 530, 50, "F26")
        assert result == False

    def test_generateEnrollmentID(self):
        """Test that a new enrollment ID is generated."""
        result = generateEnrollmentID()
        
        assert isinstance(result, int)
        assert result > 0