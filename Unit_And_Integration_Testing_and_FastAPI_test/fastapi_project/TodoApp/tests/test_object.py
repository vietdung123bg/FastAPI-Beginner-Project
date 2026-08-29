import pytest

class Student:
    def __init__(self, fisrt_name: str, last_name: str, major: str, years: int):
        self.first_name = fisrt_name
        self.last_name = last_name
        self.major = major
        self.years = years

# init data
@pytest.fixture
def default_student() -> Student:
    return Student("John", "Doe", "Computer Science", 3)




def test_person_initialization(default_student):
    assert default_student.first_name == "John", "First name should be John"
    assert default_student.last_name == "Doe", "Last name should be Doe"
    assert default_student.major == "Computer Science", "Major should be Computer Science"
    assert default_student.years == 4, "Years should be 3"