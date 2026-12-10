from database import createUser, getDB
from mysql.connector import IntegrityError
from app import app

# test that a user 
class Test_createUser:
    """Call and tests written by Faith"""

    def test_createUser_success(self):
        """Test that a user can be successfully created."""

        userID = "UNT001"
        firstName = "Unittest1"
        lastName = "User1"
        email = "unittesting001@test.com"
        role = "stu"

        try:
            createUser(userID, firstName, lastName, email, role)

            db = getDB()
            cursor = db.cursor()

            cursor.execute(
                "SELECT * FROM `user` WHERE userID = %s",
                (userID,)
            )

            result = cursor.fetchone()

            assert result is not None
            assert result[0] == userID
            assert result[1] == firstName
            assert result[2] == lastName
            assert result[3] == email
            assert result[4] == role

            cursor.close()
            db.close()

        finally:
            db = getDB()
            cursor = db.cursor()
            cursor.execute("DELETE FROM " \
            "`user` WHERE userID = %s", (userID, ) )
            db.commit()
            cursor.close()
            db.close()

    def test_createUser_duplicateID(self):
        """Test that a duplicate user ID is rejected."""

        duplicateRejected = False

        try:
            createUser(
                "ADM001",
                "Another",
                "User",
                "another@test.com",
                "ins"
            )
        except IntegrityError:
            duplicateRejected = True

        assert duplicateRejected == True

    def test_createUser_duplicateEmail(self):
        """Test that a duplicate email is rejected."""

        db = getDB()
        cursor = db.cursor()

        cursor.execute(
            "SELECT email FROM `user` WHERE userID = %s",
            ("ADM001",)
        )

        result = cursor.fetchone()
        existingEmail = result[0]

        cursor.close()
        db.close()

        duplicateRejected = False

        try:
            createUser(
                "UNT002",
                "Unittest2",
                "User2",
                existingEmail,
                "ins"
            )
        except IntegrityError:
            duplicateRejected = True

        assert duplicateRejected == True

    def test_addUser_success(self):
        """Test that a user can be created through the application."""

        client = app.test_client()
        user = {
            "userID": "UNT003",
            "firstName": "UnitTest3",
            "lastName": "User3",
            "email": "unittesting003@test.com",
            "role": "stu"
        }

        response = client.post("/users", json=user)
        assert response.status_code == 201

        # Clean up the test user
        db = getDB()
        cursor = db.cursor()
        cursor.execute( "DELETE FROM `user` WHERE userID = %s", (user["userID"],) )
        db.commit()
        cursor.close()
        db.close()

    def test_addUser_missingInformation(self):
        """Test that a user cannot be created if information is missing."""

        client = app.test_client()

        user = {
            "userID": "UNT004",
            "firstName": "UnnitTest4",
            "lastName": "User4",
            "role": "stu"
        }

        response = client.post("/users", json=user)

        assert response.status_code == 400