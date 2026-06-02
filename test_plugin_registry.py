import pytest

from plugin_registry import (
    DuplicatePluginError,
    InvalidPluginError,
    Plugin,
    PluginNotFoundError,
    PluginRegistry,
)


class UpperPlugin:
    def __init__(self, name: str) -> None:
        self.name = name

    def process(self, value: object) -> object:
        return str(value).upper()


class FuncPlugin:
    def __init__(self, name: str, fn) -> None:
        self.name = name
        self.process = fn


def test_register_and_get() -> None:
    reg = PluginRegistry()
    plugin = UpperPlugin("upper")
    reg.register(plugin)
    assert reg.get("upper") is plugin


def test_object_with_attributes_without_inheritance() -> None:
    reg = PluginRegistry()
    plugin = FuncPlugin("wrap", lambda value: value)
    reg.register(plugin)
    assert reg.get("wrap") is plugin


def test_process_not_callable_rejected() -> None:
    class Broken:
        name = "broken"
        process = 42

    reg = PluginRegistry()
    with pytest.raises(InvalidPluginError):
        reg.register(Broken())


def test_missing_process_rejected() -> None:
    class NoProcess:
        name = "x"

    reg = PluginRegistry()
    with pytest.raises(InvalidPluginError):
        reg.register(NoProcess())


def test_missing_name_rejected() -> None:
    class NoName:
        def process(self, value: object) -> object:
            return value

    reg = PluginRegistry()
    with pytest.raises(InvalidPluginError):
        reg.register(NoName())


def test_name_not_string_rejected() -> None:
    class BadName:
        name = 123

        def process(self, value: object) -> object:
            return value

    reg = PluginRegistry()
    with pytest.raises(InvalidPluginError):
        reg.register(BadName())


def test_duplicate_name_raises() -> None:
    reg = PluginRegistry()
    reg.register(UpperPlugin("dup"))
    with pytest.raises(DuplicatePluginError):
        reg.register(UpperPlugin("dup"))


def test_unregister_removes_plugin() -> None:
    reg = PluginRegistry()
    reg.register(UpperPlugin("a"))
    reg.unregister("a")
    with pytest.raises(PluginNotFoundError):
        reg.get("a")


def test_unregister_missing_raises() -> None:
    reg = PluginRegistry()
    with pytest.raises(PluginNotFoundError):
        reg.unregister("nope")


def test_get_missing_raises() -> None:
    reg = PluginRegistry()
    with pytest.raises(PluginNotFoundError):
        reg.get("nope")


def test_reregister_after_unregister() -> None:
    reg = PluginRegistry()
    reg.register(UpperPlugin("a"))
    reg.unregister("a")
    second = UpperPlugin("a")
    reg.register(second)
    assert reg.get("a") is second


def test_iteration_preserves_order() -> None:
    reg = PluginRegistry()
    names = ["one", "two", "three"]
    for n in names:
        reg.register(UpperPlugin(n))
    assert [p.name for p in reg] == names


def test_order_after_unregister_and_add() -> None:
    reg = PluginRegistry()
    for n in ["a", "b", "c"]:
        reg.register(UpperPlugin(n))
    reg.unregister("b")
    reg.register(UpperPlugin("d"))
    assert [p.name for p in reg] == ["a", "c", "d"]


def test_isinstance_protocol_runtime_check() -> None:
    plugin = UpperPlugin("ok")
    assert isinstance(plugin, Plugin)


def test_isinstance_protocol_rejects_incomplete() -> None:
    class Partial:
        name = "p"

    assert not isinstance(Partial(), Plugin)


def test_process_actually_works() -> None:
    reg = PluginRegistry()
    plugin = UpperPlugin("up")
    reg.register(plugin)
    assert reg.get("up").process("hello") == "HELLO"
