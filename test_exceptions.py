import json
import sys
from jsonpath_ng import parse
from jsonpath_ng.exceptions import (
    NullPointerException,
    IndexOutOfBoundsError,
    KeyNotFoundError,
    TypeMismatchError,
    UpdateError
)

def test_exceptions():
    # 测试数据
    data = {
        "name": "John",
        "age": 30,
        "address": {
            "street": "123 Main St",
            "city": "Anytown"
        },
        "hobbies": ["reading", "hiking", "coding"],
        "null_value": None
    }

    print("Testing JSONPath exception handling...")
    print("=" * 60)

    # 测试1: 尝试访问不存在的键
    print("\nTest 1: Accessing non-existent key")
    try:
        result = parse("$.nonexistent").find(data)
        print(f"  Unexpected result: {result}")
    except KeyNotFoundError as e:
        print(f"  Expected KeyNotFoundError: {e}")
    except Exception as e:
        print(f"  Unexpected exception: {type(e).__name__}: {e}")

    # 测试2: 尝试访问None的属性
    print("\nTest 2: Accessing property of null")
    try:
        result = parse("$.null_value.property").find(data)
        print(f"  Unexpected result: {result}")
    except NullPointerException as e:
        print(f"  Expected NullPointerException: {e}")
    except Exception as e:
        print(f"  Unexpected exception: {type(e).__name__}: {e}")

    # 测试3: 尝试访问超出数组长度的索引
    print("\nTest 3: Accessing array index out of bounds")
    try:
        result = parse("$.hobbies[5]").find(data)
        print(f"  Unexpected result: {result}")
    except IndexOutOfBoundsError as e:
        print(f"  Expected IndexOutOfBoundsError: {e}")
    except Exception as e:
        print(f"  Unexpected exception: {type(e).__name__}: {e}")

    # 测试4: 尝试对非数组使用索引
    print("\nTest 4: Using index on non-array")
    try:
        result = parse("$.name[0]").find(data)
        print(f"  Result: {result}")
    except TypeMismatchError as e:
        print(f"  Expected TypeMismatchError: {e}")
    except Exception as e:
        print(f"  Unexpected exception: {type(e).__name__}: {e}")

    # 测试5: 尝试更新不存在的键
    print("\nTest 5: Updating non-existent key")
    try:
        result = parse("$.nonexistent").update(data, "new value")
        print(f"  Unexpected result: {result}")
    except UpdateError as e:
        print(f"  Expected UpdateError: {e}")
    except Exception as e:
        print(f"  Unexpected exception: {type(e).__name__}: {e}")

    # 测试6: 安全导航操作符
    print("\nTest 6: Safe navigation operator")
    try:
        # 这应该不会引发异常
        result = parse("$.null_value?.property").find(data)
        print(f"  Result: {result} (no exception expected)")
    except Exception as e:
        print(f"  Unexpected exception: {type(e).__name__}: {e}")

    # 测试7: 过滤操作
    print("\nTest 7: Filter operation with invalid condition")
    try:
        # 这应该会引发异常,因为 age 不是字符串
        result = parse("$[?(@.age == '30')]").find(data)
        print(f"  Result: {result}")
    except Exception as e:
        print(f"  Exception: {type(e).__name__}: {e}")

    print("\n" + "=" * 60)
    print("Test completed!")

if __name__ == "__main__":
    try:
        test_exceptions()
    except Exception as e:
        print(f"\nUnexpected error in test script: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()