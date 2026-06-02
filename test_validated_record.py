import pytest

from validated_record import Field, ValidatedRecord, ValidationError


class User(ValidatedRecord):
    name = Field(str)
    age = Field(int, min_value=0)


class Employee(User):
    salary = Field(float, min_value=0.0)


def test_create_and_read() -> None:
    user = User(name="Alice", age=20)
    assert user.name == "Alice"
    assert user.age == 20


def test_change_value_after_create() -> None:
    user = User(name="Alice", age=20)
    user.age = 21
    assert user.age == 21


def test_two_instances_do_not_share_state() -> None:
    first = User(name="Alice", age=20)
    second = User(name="Bob", age=30)
    assert first.name == "Alice"
    assert second.name == "Bob"
    second.age = 31
    assert first.age == 20
    assert second.age == 31


def test_inheritance_collects_all_fields() -> None:
    worker = Employee(name="Alice", age=20, salary=100.0)
    assert worker.name == "Alice"
    assert worker.age == 20
    assert worker.salary == 100.0


def test_wrong_type_on_init() -> None:
    with pytest.raises(ValidationError):
        User(name=123, age=20)


def test_wrong_type_on_assignment() -> None:
    user = User(name="Alice", age=20)
    with pytest.raises(ValidationError):
        user.age = "old"


def test_below_min_value() -> None:
    with pytest.raises(ValidationError):
        User(name="Alice", age=-1)


def test_below_min_value_on_assignment() -> None:
    user = User(name="Alice", age=20)
    with pytest.raises(ValidationError):
        user.age = -5


def test_bool_is_not_int() -> None:
    with pytest.raises(ValidationError):
        User(name="Alice", age=True)


def test_unknown_field() -> None:
    with pytest.raises(ValidationError):
        User(name="Alice", age=20, extra=1)


def test_missing_field() -> None:
    with pytest.raises(ValidationError):
        User(name="Alice")


def test_to_dict() -> None:
    user = User(name="Alice", age=20)
    assert user.to_dict() == {"name": "Alice", "age": 20}


def test_schema() -> None:
    assert User.schema() == {
        "name": {"type": str, "min_value": None},
        "age": {"type": int, "min_value": 0},
    }


def test_schema_inheritance() -> None:
    schema = Employee.schema()
    assert set(schema) == {"name", "age", "salary"}
    assert schema["salary"] == {"type": float, "min_value": 0.0}


def test_field_descriptor_access_on_class() -> None:
    assert isinstance(User.__dict__["name"], Field)


def test_read_unset_field_raises() -> None:
    user = User.__new__(User)
    with pytest.raises(AttributeError):
        user.name
