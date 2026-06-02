import pytest

from strict_config import FrozenConfigError, StrictConfig, UnknownFieldError


def test_attributes_accessible() -> None:
    cfg = StrictConfig(host="localhost", port=8080, debug=False)
    assert cfg.host == "localhost"
    assert cfg.port == 8080
    assert cfg.debug is False


def test_different_field_sets() -> None:
    a = StrictConfig(x=1)
    b = StrictConfig(name="a", value=2, flag=True)
    assert a.x == 1
    assert b.name == "a"
    assert b.value == 2
    assert b.flag is True


def test_cannot_create_new_attribute() -> None:
    cfg = StrictConfig(host="localhost", port=8080)
    with pytest.raises(AttributeError):
        cfg.potr = 123


def test_new_attribute_raises_frozen_error() -> None:
    cfg = StrictConfig(host="localhost")
    with pytest.raises(FrozenConfigError):
        cfg.typo = 1


def test_can_reassign_existing_field() -> None:
    cfg = StrictConfig(port=8080)
    cfg.port = 9090
    assert cfg.port == 9090


def test_fields_returns_names() -> None:
    cfg = StrictConfig(host="localhost", port=8080, debug=False)
    assert cfg.fields() == ("host", "port", "debug")


def test_as_dict_returns_values() -> None:
    cfg = StrictConfig(host="localhost", port=8080, debug=False)
    assert cfg.as_dict() == {"host": "localhost", "port": 8080, "debug": False}


def test_as_dict_is_a_copy() -> None:
    cfg = StrictConfig(port=8080)
    snapshot = cfg.as_dict()
    snapshot["port"] = 0
    assert cfg.port == 8080


def test_reading_unknown_field_raises() -> None:
    cfg = StrictConfig(host="localhost")
    with pytest.raises(UnknownFieldError):
        _ = cfg.missing


def test_field_named_like_method_does_not_shadow_method() -> None:
    cfg = StrictConfig(fields="value", as_dict=42)
    # Методы остаются вызываемыми
    assert callable(cfg.fields)
    assert callable(cfg.as_dict)
    # А значения доступны через служебные методы
    assert cfg.as_dict() == {"fields": "value", "as_dict": 42}
    assert cfg.fields() == ("fields", "as_dict")


def test_reassign_field_named_like_method_keeps_method() -> None:
    cfg = StrictConfig(fields="v")
    cfg.fields = "w"
    assert callable(cfg.fields)
    assert cfg.as_dict() == {"fields": "w"}


def test_no_dict_due_to_slots() -> None:
    cfg = StrictConfig(host="localhost")
    assert not hasattr(cfg, "__dict__")


def test_cannot_delete_field() -> None:
    cfg = StrictConfig(host="localhost")
    with pytest.raises(FrozenConfigError):
        del cfg.host


def test_empty_config() -> None:
    cfg = StrictConfig()
    assert cfg.fields() == ()
    assert cfg.as_dict() == {}


def test_repr_roundtrips_fields() -> None:
    cfg = StrictConfig(host="localhost", port=8080)
    text = repr(cfg)
    assert "host='localhost'" in text
    assert "port=8080" in text
