"""
Test functions related to department chair evaluations.  
"""

from database import (
    getDeptEvaluationCourses,
    getDeptCourseSections,
    getDeptSectionSubmissions,
)

class Test_getDeptEvaluationCourses:
    """
    Tests for function getDeptEvaluationCourses. - Faith 
    """

    # variables for test
    testDeptChairID = "LEU001"

    expectedKeys = [
        "courseID",
        "name",
        "openSectionCount"
    ]

    expectedCourses = [156, 170, 530]

    def test_deptCoursesExist(self):
        """Check that function returns courses with open evaluations."""  

        courses = getDeptEvaluationCourses(self.testDeptChairID)

        # Check there are courses returned
        assert len(courses) > 0

        for course in courses: 
            assert list(course.keys()) == self.expectedKeys 

        softwareEngineering = next(course for course in courses if course["courseID"] == 530)

        assert softwareEngineering["openSectionCount"] == 1


class Test_getDeptCourseSections:
    """
    Tests for function getDeptCourseSections. - Faith 
    """

    # variables for test
    testDeptChairID = "LEU001"
    testCourseID = 530

    expectedSections = ["CSC-530-050-f26", "CSC-530-51-F26"]

    def test_deptSectionsExist(self):
        """Check that function returns open evaluation sections for a course."""

        sections = getDeptCourseSections(
            self.testDeptChairID,
            self.testCourseID
        )

        # check evaluation IDs
        assert [section["evalID"] for section in sections] == self.expectedSections


class Test_getDeptSectionSubmissions:
    """
    Tests for function getDeptSectionSubmissions. - Faith 
    """

    # variables for test
    testDeptChairID = "LEU001"
    testEvalID = "CSC-530-050-f26"
    testEvalIDNone = "CSC-530-51-F26"

    expectedStudents = ['BLO001', 'CYR001', 'KAH001', 'STU404', 'STY001']

    def test_deptSubmissionsExist(self):
        """Check that function returns students who submitted an evaluation."""

        submissions = getDeptSectionSubmissions(
            self.testDeptChairID,
            self.testEvalID
        )
        print([student["studentID"] for student in submissions])
        # check student IDs
        assert [student["studentID"] for student in submissions] == self.expectedStudents
