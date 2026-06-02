from typing import Iterator, Protocol, runtime_checkable


@runtime_checkable
class Plugin(Protocol):
    name: str

    def process(self, value: object) -> object: ...


class PluginError(Exception):
    """Базовая ошибка реестра плагинов"""


class InvalidPluginError(PluginError):
    """Плагин не соответствует контракту"""


class DuplicatePluginError(PluginError):
    """Имя плагина уже зарегистрировано"""


class PluginNotFoundError(PluginError):
    """Плагин с указанным именем не найден"""


class PluginRegistry:
    def __init__(self) -> None:
        self._plugins: dict[str, Plugin] = {}

    def register(self, plugin: object) -> None:
        valid = self._validate(plugin)
        if valid.name in self._plugins:
            raise DuplicatePluginError(
                f"Плагин с именем {valid.name} уже зарегистрирован"
            )
        self._plugins[valid.name] = valid

    def unregister(self, name: str) -> None:
        if name not in self._plugins:
            raise PluginNotFoundError(f"Плагин с именем {name} не найден")
        del self._plugins[name]

    def get(self, name: str) -> object:
        if name not in self._plugins:
            raise PluginNotFoundError(f"Плагин с именем {name} не найден")
        return self._plugins[name]

    def __iter__(self) -> Iterator[Plugin]:
        return iter(self._plugins.values())

    @staticmethod
    def _validate(plugin: object) -> Plugin:
        if not isinstance(plugin, Plugin):
            raise InvalidPluginError("Плагин не соответствует контракту Plugin")
        if not isinstance(plugin.name, str):
            raise InvalidPluginError("Атрибут name должен быть строкой")
        if not callable(plugin.process):
            raise InvalidPluginError("Атрибут process должен быть вызываемым")
        return plugin
