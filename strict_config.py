from copy import deepcopy


class UnknownFieldError(AttributeError):
    """Попытка обратиться к полю, которого нет в конфигурации"""


class FrozenConfigError(AttributeError):
    """Попытка создать новое поле после инициализации"""


class StrictConfig:
    __slots__ = ("_values",)

    def __init__(self, **fields: object) -> None:
        # Значения храним в приватном словаре, а не как обычные атрибуты,
        # чтобы поле с именем метода не затирало метод
        object.__setattr__(self, "_values", dict(fields))

    def fields(self) -> tuple[str, ...]:
        """Имена допустимых полей в порядке объявления"""
        return tuple(object.__getattribute__(self, "_values").keys())

    def as_dict(self) -> dict[str, object]:
        """Глубокая копия текущих значений всех полей"""
        return deepcopy(object.__getattribute__(self, "_values"))

    def __getattr__(self, name: str) -> object:
        values = object.__getattribute__(self, "_values")
        if name in values:
            return values[name]
        raise UnknownFieldError(
            f"у {type(self).__name__} нет поля {name!r}",
            f"известные поля: {tuple(values)}",
        )

    def __setattr__(self, name: str, value: object) -> None:
        values = object.__getattribute__(self, "_values")
        if name not in values:
            raise FrozenConfigError(
                f"нельзя создать новое поле {name!r} у {type(self).__name__}, "
                f"известные поля: {tuple(values)}"
            )
        values[name] = value

    def __delattr__(self, name: str) -> None:
        raise FrozenConfigError(f"нельзя удалить поле {name!r} у {type(self).__name__}")

    def __repr__(self) -> str:
        values = object.__getattribute__(self, "_values")
        parts = ", ".join(f"{key}={value!r}" for key, value in values.items())
        return f"{type(self).__name__}({parts})"
