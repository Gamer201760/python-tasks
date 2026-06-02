from collections.abc import Callable, Iterable, Iterator
from typing import Any, Generic, TypeVar

T = TypeVar("T")
R = TypeVar("R")

# Операция строит новый итератор поверх переданного итератора
_Operation = Callable[[Iterator[Any]], Iterator[Any]]


class LazyTable(Generic[T]):
    """Ленивая таблица строк с отложенной обработкой источника"""

    # Если источник одноразовый (например генератор), повторная итерация
    # даст пустой результат так как источник уже исчерпан
    # Если источник повторяемый (например список), таблицу можно обходить много раз

    def __init__(self, rows: Iterable[T]) -> None:
        self._rows = rows
        self._ops: tuple[_Operation, ...] = ()

    @staticmethod
    def _where_op(predicate: Callable[[T], bool]) -> _Operation:
        # Предикат вызывается только при вытягивании очередного элемента
        def apply(iterator: Iterator[T]) -> Iterator[T]:
            return (item for item in iterator if predicate(item))

        return apply

    @staticmethod
    def _select_op(mapper: Callable[[T], R]) -> _Operation:
        # Преобразование вызывается только при вытягивании очередного элемента
        def apply(iterator: Iterator[T]) -> Iterator[R]:
            return (mapper(item) for item in iterator)

        return apply

    @staticmethod
    def _take_gen(iterator: Iterator[T], count: int) -> Iterator[T]:
        # При count равном нулю источник не запрашивается совсем
        if count <= 0:
            return
        taken = 0
        for item in iterator:
            yield item
            taken += 1
            if taken >= count:
                return

    @staticmethod
    def _take_op(count: int) -> _Operation:
        def apply(iterator: Iterator[T]) -> Iterator[T]:
            return LazyTable._take_gen(iterator, count)

        return apply

    def _extend(self, op: _Operation) -> "LazyTable[Any]":
        new_table: "LazyTable[Any]" = LazyTable(self._rows)
        new_table._ops = self._ops + (op,)
        return new_table

    def where(self, predicate: Callable[[T], bool]) -> "LazyTable[T]":
        """Лениво отфильтровать строки по предикату"""
        return self._extend(self._where_op(predicate))

    def select(self, mapper: Callable[[T], R]) -> "LazyTable[R]":
        """Лениво преобразовать каждую строку"""
        return self._extend(self._select_op(mapper))

    def take(self, count: int) -> "LazyTable[T]":
        """Лениво ограничить число строк"""
        if count < 0:
            raise ValueError("count не может быть отрицательным")
        return self._extend(self._take_op(count))

    def __iter__(self) -> Iterator[T]:
        iterator: Iterator[Any] = iter(self._rows)
        for op in self._ops:
            iterator = op(iterator)
        return iterator
