import itertools

import pytest

from lazy_table import LazyTable


def test_source_list():
    rows = [{"age": 20, "name": "a"}, {"age": 10, "name": "b"}]
    result = LazyTable(rows).where(lambda r: r["age"] >= 18).select(lambda r: r["name"])
    assert list(result) == ["a"]


def test_source_generator():
    def gen():
        yield 1
        yield 2
        yield 3

    result = LazyTable(gen()).select(lambda x: x * 2)
    assert list(result) == [2, 4, 6]


def test_infinite_source_with_take():
    table = LazyTable(itertools.count(0))
    result = table.where(lambda x: x % 2 == 0).take(3)
    assert list(result) == [0, 2, 4]


def test_take_zero_does_not_touch_source():
    def boom():
        raise AssertionError("источник не должен запрашиваться")
        yield

    result = LazyTable(boom()).take(0)
    assert list(result) == []


def test_take_zero_does_not_call_predicate():
    calls = []

    def predicate(x):
        calls.append(x)
        return True

    result = LazyTable([1, 2, 3]).where(predicate).take(0)
    assert list(result) == []
    assert calls == []


def test_reiteration_on_reusable_source():
    rows = [1, 2, 3]
    table = LazyTable(rows).select(lambda x: x + 1)
    assert list(table) == [2, 3, 4]
    assert list(table) == [2, 3, 4]


def test_one_time_source_exhausts_after_first_pass():
    table = LazyTable(iter([1, 2, 3]))
    assert list(table) == [1, 2, 3]
    assert list(table) == []


def test_operations_applied_in_order():
    order = []

    def first(x):
        order.append(("where", x))
        return x > 1

    def second(x):
        order.append(("select", x))
        return x * 10

    result = LazyTable([1, 2, 3]).where(first).select(second)
    assert list(result) == [20, 30]
    assert order == [
        ("where", 1),
        ("where", 2),
        ("select", 2),
        ("where", 3),
        ("select", 3),
    ]


def test_no_premature_execution():
    calls = []

    def mapper(x):
        calls.append(x)
        return x

    table = LazyTable([1, 2, 3]).select(mapper)
    assert calls == []
    iterator = iter(table)
    assert calls == []
    assert next(iterator) == 1
    assert calls == [1]


def test_take_larger_than_source():
    result = LazyTable([1, 2]).take(10)
    assert list(result) == [1, 2]


def test_negative_take_raises():
    with pytest.raises(ValueError):
        LazyTable([1, 2]).take(-1)


def test_chained_take_after_select():
    result = LazyTable(itertools.count(1)).select(lambda x: x * x).take(4)
    assert list(result) == [1, 4, 9, 16]
