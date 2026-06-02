class ValidationError(ValueError):
    """Значение не прошло проверку поля"""


class Field:
    def __init__(self, field_type: type, min_value: int | float | None = None) -> None:
        self._type = field_type
        self._min_value = min_value
        self._name = ""

    def __set_name__(self, owner: type, name: str) -> None:
        self._name = name

    @property
    def field_type(self) -> type:
        return self._type

    @property
    def min_value(self) -> int | float | None:
        return self._min_value

    def validate(self, value: object) -> None:
        """Проверить тип и нижнюю границу значения"""
        # bool является подклассом int, поэтому отсекаем его явно
        if isinstance(value, bool) and self._type is not bool:
            raise ValidationError(
                f"поле {self._name!r} ожидает тип {self._type.__name__}, получено bool"
            )
        if not isinstance(value, self._type):
            raise ValidationError(
                f"поле {self._name!r} ожидает тип {self._type.__name__}, "
                f"получено {type(value).__name__}"
            )
        if self._min_value is not None and isinstance(value, (int, float)):
            if value < self._min_value:
                raise ValidationError(
                    f"поле {self._name!r} должно быть не меньше {self._min_value}, "
                    f"получено {value}"
                )

    def __get__(self, instance: object, owner: type) -> object:
        if instance is None:
            return self
        store = instance.__dict__
        if self._name not in store:
            raise AttributeError(f"поле {self._name!r} не задано")
        return store[self._name]

    def __set__(self, instance: object, value: object) -> None:
        self.validate(value)
        # Значения храним в словаре конкретного экземпляра,
        # чтобы данные разных объектов не смешивались
        instance.__dict__[self._name] = value


class ValidatedRecord:
    def __init__(self, **values: object) -> None:
        fields = type(self)._fields()
        unknown = set(values) - set(fields)
        if unknown:
            raise ValidationError(
                f"неизвестные поля для {type(self).__name__}: {sorted(unknown)}"
            )
        missing = set(fields) - set(values)
        if missing:
            raise ValidationError(
                f"не заданы поля для {type(self).__name__}: {sorted(missing)}"
            )
        for name, value in values.items():
            setattr(self, name, value)

    @classmethod
    def _fields(cls) -> dict[str, Field]:
        """Собрать поля класса с учётом наследования"""
        result: dict[str, Field] = {}
        # Идём от базовых классов к производным, чтобы переопределения работали
        for klass in reversed(cls.__mro__):
            for name, attr in vars(klass).items():
                if isinstance(attr, Field):
                    result[name] = attr
        return result

    def to_dict(self) -> dict[str, object]:
        """Текущие значения всех полей экземпляра"""
        return {name: getattr(self, name) for name in type(self)._fields()}

    @classmethod
    def schema(cls) -> dict[str, object]:
        """Описание полей класса: тип и нижняя граница"""
        return {
            name: {"type": field.field_type, "min_value": field.min_value}
            for name, field in cls._fields().items()
        }
