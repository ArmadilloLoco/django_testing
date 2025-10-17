import pytest
from rest_framework.test import APIClient
from model_bakery import baker

from students.models import Student, Course


@pytest.fixture
def client():
    return APIClient()

@pytest.fixture
def student_factory():
    def factory(*args, **kwargs):
        return baker.make(Student, *args, **kwargs)

    return factory

@pytest.fixture
def course_factory():
    def factory(*args, **kwargs):
        return baker.make(Course, *args, **kwargs)

    return factory

@pytest.mark.django_db
def test_retrieve_course(client, course_factory):
    # Create a course using the factory
    course = course_factory()

    # Make a request through the test client
    response = client.get(f'/api/v1/courses/{course.id}/')

    # Check that we got a valid response with the correct status code
    assert response.status_code == 200
    assert response.data['id'] == course.id
    assert response.data['name'] == course.name

@pytest.mark.django_db
def test_list_courses(client, course_factory):
    # Arrange
    courses = course_factory(_quantity=5)
    url = '/api/v1/courses/'

    # Act
    response = client.get(url)

    # Assert
    assert response.status_code == 200
    assert len(response.data) == 5
    for i, course in enumerate(courses):
        assert response.data[i]['id'] == course.id
        assert response.data[i]['name'] == course.name

@pytest.mark.django_db
def test_filter_courses_by_id(client, course_factory):
    # Arrange
    courses = course_factory(_quantity=3)
    target_course = courses[1]

    # Act
    response = client.get(
        '/api/v1/courses/', 
        data={
            'id': target_course.id
            }
        )

    # Assert
    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]['id'] == target_course.id


@pytest.mark.django_db
def test_filter_courses_by_name(client, course_factory):
    # Arrange
    course_factory(name="Math")
    course_factory(name="Physics")
    target_name = "Biology"
    course_factory(name=target_name)

    # Act
    response = client.get(
        '/api/v1/courses/',
        data={
            'name': target_name
            }
        )

    # Assert
    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]['name'] == target_name

@pytest.mark.django_db
def test_create_course(client):
    # Arrange

    # Act
    response = client.post(
        '/api/v1/courses/',
        data={
            'name': 'New Course'
            }, 
        format='json'
        )

    # Assert
    assert response.status_code == 201
    assert response.data['name'] == 'New Course'
    assert Course.objects.filter(name='New Course').exists()


@pytest.mark.django_db
def test_update_course(client, course_factory):
    # Arrange
    course = course_factory(_quantity=1)[0]

    # Act
    response = client.patch(
        f'/api/v1/courses/{course.id}/',
        data={
            'name': 'Updated Course Name'
            }, 
        format='json')

    # Assert
    assert response.status_code == 200
    assert response.data['name'] == 'Updated Course Name'
    course.refresh_from_db()
    assert course.name == 'Updated Course Name'


@pytest.mark.django_db
def test_delete_course(client, course_factory):
    # Arrange
    course = course_factory(_quantity=1)[0]

    # Act
    response = client.delete(f'/api/v1/courses/{course.id}/')

    # Assert
    assert response.status_code == 204
    assert not Course.objects.filter(id=course.id).exists()