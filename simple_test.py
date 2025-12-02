import json
import sys
from jsonpath_ng import parse

def simple_test():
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

    print("Testing simple JSONPath functionality...")
    print("=" * 60)

    # 测试基本查询
    print("\nTest 1: Basic query - $.name")
    try:
        result = parse("$.name").find(data)
        print(f"  Result: {result}")
        if result:
            print(f"  Value: {result[0].value}")
    except Exception as e:
        print(f"  Exception: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()

    # 测试数组查询
    print("\nTest 2: Array query - $.hobbies[0]")
    try:
        result = parse("$.hobbies[0]").find(data)
        print(f"  Result: {result}")
        if result:
            print(f"  Value: {result[0].value}")
    except Exception as e:
        print(f"  Exception: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()

    # 测试嵌套查询
    print("\nTest 3: Nested query - $.address.city")
    try:
        result = parse("$.address.city").find(data)
        print(f"  Result: {result}")
        if result:
            print(f"  Value: {result[0].value}")
    except Exception as e:
        print(f"  Exception: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "=" * 60)
    print("Test completed!")

if __name__ == "__main__":
    try:
        simple_test()
    except Exception as e:
        print(f"\nUnexpected error in test script: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()