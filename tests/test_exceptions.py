import pytest
import json

from jsonpath_ng import parse as base_parse, set_max_recursion_depth, set_debug_mode
from jsonpath_ng.exceptions import (
    JsonPathParserError, NullPointerException, KeyNotFoundError,
    IndexOutOfBoundsError, RecursionDepthExceededError, TypeMismatchError
)
from jsonpath_ng.ext import parse as ext_parse


@pytest.mark.parametrize(
    "path",
    (
        "foo[*.bar.baz",
        "foo.bar.`grandparent`.baz",
        "foo[*",
        # `len` extension not available in the base parser
        "foo.bar.`len`",
    ),
)
def test_rw_exception_subclass(path):
    with pytest.raises(JsonPathParserError):
        base_parse(path)


@pytest.mark.parametrize(
    "path",
    (
        "foo[*.bar.baz",
        "foo.bar.`grandparent`.baz",
        "foo[*",
    ),
)
def test_ext_exception_subclass(path):
    with pytest.raises(JsonPathParserError):
        ext_parse(path)


def test_null_pointer_exception():
    data = {"foo": None}
    jsonpath = base_parse("foo.bar")
    with pytest.raises(NullPointerException) as excinfo:
        jsonpath.find(data)
    assert "尝试访问 null 的子节点" in str(excinfo.value)


def test_safe_navigation_operator():
    data = {"foo": None, "bar": {"baz": 42}}
    
    # 安全导航访问null节点不会抛出异常
    jsonpath1 = base_parse("foo?.bar")
    result1 = jsonpath1.find(data)
    assert len(result1) == 0
    
    # 安全导航访问存在的节点正常工作
    jsonpath2 = base_parse("bar?.baz")
    result2 = jsonpath2.find(data)
    assert len(result2) == 1
    assert result2[0].value == 42


def test_key_not_found_error():
    data = {"foo": {"bar": 42}}
    jsonpath = base_parse("foo.baz")
    with pytest.raises(KeyNotFoundError) as excinfo:
        jsonpath.find(data)
    assert "键 'baz' 不存在" in str(excinfo.value)


def test_index_out_of_bounds_error():
    data = {"foo": [1, 2, 3]}
    jsonpath = base_parse("foo[5]")
    with pytest.raises(IndexOutOfBoundsError) as excinfo:
        jsonpath.find(data)
    assert "索引 5 超出范围" in str(excinfo.value)


def test_type_mismatch_error():
    data = {"foo": "not a list"}
    jsonpath = base_parse("foo[0]")
    with pytest.raises(TypeMismatchError) as excinfo:
        jsonpath.find(data)
    assert "类型不匹配" in str(excinfo.value)
    assert "预期 list 或 dict，实际得到 str" in str(excinfo.value)


def test_recursion_depth_exceeded():
    # 创建递归嵌套数据
    recursive_data = {}
    recursive_data['self'] = recursive_data
    
    set_max_recursion_depth(10)
    jsonpath = base_parse("$..self")
    
    with pytest.raises(RecursionDepthExceededError) as excinfo:
        jsonpath.find(recursive_data)
    assert "递归深度超出限制" in str(excinfo.value)


def test_extended_safe_navigation():
    from jsonpath_ng.ext import parse as ext_parse
    
    data = {"foo": None, "bar": {"baz": 42, "list": [1, 2, 3]}}
    
    # 安全导航访问null节点不会抛出异常
    jsonpath1 = ext_parse("foo?.bar")
    result1 = jsonpath1.find(data)
    assert len(result1) == 0
    
    # 扩展语法结合安全导航
    jsonpath2 = ext_parse("bar?.list[?@ > 1]")
    result2 = jsonpath2.find(data)
    assert len(result2) == 2
    assert [match.value for match in result2] == [2, 3]
    
    # 安全导航结合算术运算
    jsonpath3 = ext_parse("bar?.baz + 8")
    result3 = jsonpath3.find(data)
    assert len(result3) == 1
    assert result3[0].value == 50
