"""
File: 
    test_codeOneUnitTestAssignment_faith.py

Purpose: 
    - Unit tests for the database functions createUser, 
        add_standardQuestions, edit_evaluationQuestion. 
    - These tests verify user creation, standard question insertion, 
        and evaluation question updates without requiring a live database. 
    - Tests utilize pytest and mock objects. 

Creator: 
    File and all tests were written by Faith 

Creation Date: 
    November 15th 

Last Modified Date: 
    December 16th 

"""

# Imports 
from unittest.mock import Mock, patch
import database


def test_createUser():
    """
    Tests that a student user is created with the correct information 
    and that a corresponding (student) record is inserted. 

    Test written by Faith 
    """

    # Initialize the mock database (db)
    fakeDB = Mock()
    fakeCursor = Mock()
    fakeDB.cursor.return_value = fakeCursor

    # Simulate the highest existing student ID
    fakeCursor.fetchone.return_value = (100000,)

    # Run the db function with the mock db connection
    with patch("database.getDB", return_value=fakeDB):
        database.createUser("123456", "Jane", "Doe", "jane@school.edu", "stu", None)

    # Check that the correct database operations occurred
    assert fakeCursor.execute.call_count == 3

    # Check that the user was inserted correctly 
    query, values = fakeCursor.execute.call_args_list[0][0]
    assert "INSERT INTO `user`" in query
    assert values == ("123456", "Jane", "Doe", "jane@school.edu", "stu")

    # Check that the student record was inserted correctly 
    query, values = fakeCursor.execute.call_args_list[2][0]
    assert "INSERT INTO student" in query
    assert values == ("123456", "100001")

    # Check that the database changes were saved and connections are closed 
    fakeDB.commit.assert_called_once()
    fakeCursor.close.assert_called_once()
    fakeDB.close.assert_called_once()


def test_addStandardQuestions():
    """
    Tests that 10 standard questions are inserted for a created evaluation. 

    Test written by Faith 
    """

    # Initialize the mock database (db)
    fakeDB = Mock()
    fakeCursor = Mock()
    fakeDB.cursor.return_value = fakeCursor

    # Run the db function with the mock db connection 
        # (without marking any questions as required)
    with patch("database.getDB", return_value=fakeDB):
        database.add_standardQuestions("TEST-EVAL", [])

    # Check that the standard questions were inserted 
    fakeCursor.executemany.assert_called_once()
    query, questions = fakeCursor.executemany.call_args[0]

    assert "INSERT INTO formField" in query
    assert len(questions) == 10

    # Check that all questions belong to the correct evaluation
    for question in questions:
        assert question[1] == "TEST-EVAL"

    # Check that the database changes were saved and connections are closed 
    fakeDB.commit.assert_called_once()
    fakeCursor.close.assert_called_once()
    fakeDB.close.assert_called_once()


def test_editExistingQuestion():
    """
    Tests that an existing evaluation question is successfully updated with the provided information. 

    Test written by Faith 
    """

    # Initialize the mock database (db)
    fakeDB = Mock()
    fakeCursor = Mock()
    fakeDB.cursor.return_value = fakeCursor

    # Simulate MySQL reporting that one row was updated 
    fakeCursor.rowcount = 1

    # Run the db function with the mock db connection
    with patch("database.getDB", return_value=fakeDB):
        result = database.edit_evaluationQuestion(
            "TEST-EVAL", 1, "Updated question?", "shortText", "course", None
        )

    # Check that the correct UPDATE query was executed 
    fakeCursor.execute.assert_called_once()
    query, values = fakeCursor.execute.call_args[0]

    assert "UPDATE formField" in query
    assert values == ("Updated question?", "shortText", "course", None, "TEST-EVAL", 1)

    # Check that the function reports a successful update 
    assert result == 1

    # Check that the database changes were saved and connections are closed 
    fakeDB.commit.assert_called_once()
    fakeCursor.close.assert_called_once()
    fakeDB.close.assert_called_once()


def test_editNonexistentQuestion():
    """
    Tests that an attempt to update a nonexistent evaluation question returns 0.

    Test written by Faith 
    """

    # Initialize the mock database (db)
    fakeDB = Mock()
    fakeCursor = Mock()
    fakeDB.cursor.return_value = fakeCursor

    # Simulate MySQL reporting that no rows were updated 
    fakeCursor.rowcount = 0

    # Run the db function with the mock db connection
        # (and attempt to update a question that does not exist)
    with patch("database.getDB", return_value=fakeDB):
        result = database.edit_evaluationQuestion(
            "DNE-EVAL", 444, "Updated question?", "shortText", "course", None
        )

    # Check that the UPDATE query was executed 
    fakeCursor.execute.assert_called_once()

    # Check that no question was updated 
    assert result == 0

    # Check that the database changes were saved and connections are closed 
    fakeDB.commit.assert_called_once()
    fakeCursor.close.assert_called_once()
    fakeDB.close.assert_called_once()