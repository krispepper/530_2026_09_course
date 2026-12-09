from database import enrollUser, generateEnrollmentID, getDB
from app import app 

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

class Test_enrollStudentRoute:
    """
    Tests for the enrollStudent Flask route. - Faith 
    """

    def test_admin_can_access_enrollment_page(self):
        """Test that a school administrator can access the page."""

        with app.test_client() as client:
            response = client.get("/ADM001/enroll-student")

            assert response.status_code == 200

    def test_student_cannot_access_enrollment_page(self):
        """Test that a student cannot access the enrollment page."""

        with app.test_client() as client:
            response = client.get("/STY001/enroll-student")

            assert response.status_code == 200
            assert b"You do not have permission to enroll students." in response.data

    def test_instructor_cannot_access_enrollment_page(self):
        """Test that an instructor cannot access the enrollment page."""

        with app.test_client() as client:
            response = client.get("/INS001/enroll-student")

            assert response.status_code == 200
            assert b"You do not have permission to enroll students." in response.data
