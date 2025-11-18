#
# Licensed under the Apache License, Version 2.0 (the "License"); you may
# not use this file except in compliance with the License. You may obtain
# a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
# License for the specific language governing permissions and limitations
# under the License.

import operator
from typing import Union, TypeVar, Any, Optional
from .. import JSONPath, DatumInContext


OPERATOR_MAP = {
    '+': operator.add,
    '-': operator.sub,
    '*': operator.mul,
    '/': operator.truediv,
    '==': operator.eq,
    '!=': operator.ne,
    '<': operator.lt,
    '<=': operator.le,
    '>': operator.gt,
    '>=': operator.ge,
}

# Supported types for type checking
Number = Union[int, float]
JSONValueType = Union[None, bool, Number, str, list, dict]


class TypeInfo:
    """Type information about a JSONPath expression"""
    def __init__(self, name: str, is_numeric: bool = False, is_string: bool = False, is_boolean: bool = False):
        self.name = name
        self.is_numeric = is_numeric
        self.is_string = is_string
        self.is_boolean = is_boolean
        self.is_null = name == "null"


def get_type_name(value) -> str:
    """Get a human-readable type name for a value"""
    if value is None:
        return "null"
    elif isinstance(value, bool):
        return "boolean"
    elif isinstance(value, int):
        return "integer"
    elif isinstance(value, float):
        return "float"
    elif isinstance(value, str):
        return "string"
    elif isinstance(value, list):
        return "array"
    elif isinstance(value, dict):
        return "object"
    else:
        return type(value).__name__


def get_type_info(value) -> TypeInfo:
    """Get type information for a value"""
    type_name = get_type_name(value)
    return TypeInfo(
        name=type_name,
        is_numeric=type_name in ("integer", "float"),
        is_string=type_name == "string",
        is_boolean=type_name == "boolean"
    )


def check_numeric_operands(left_value, right_value, op: str) -> tuple[Number, Number]:
    """Check that both operands are numeric and return them as numbers"""
    left_type = get_type_info(left_value)
    right_type = get_type_info(right_value)
    if not (left_type.is_numeric and right_type.is_numeric):
        raise TypeError(f"Arithmetic operation '{op}' expects numeric operands, but got {left_type.name} and {right_type.name}")
    return left_value, right_value


def check_string_operands(left_value, right_value, op: str) -> tuple[str, str]:
    """Check that both operands are strings and return them"""
    left_type = get_type_info(left_value)
    right_type = get_type_info(right_value)
    if not (left_type.is_string and right_type.is_string):
        raise TypeError(f"String operation '{op}' expects string operands, but got {left_type.name} and {right_type.name}")
    return left_value, right_value


def check_comparison_operands(left_value, right_value, op: str) -> tuple:
    """Check that operands are comparable"""
    left_type = get_type_info(left_value)
    right_type = get_type_info(right_value)
    
    # Numeric types can be compared with each other
    if left_type.is_numeric and right_type.is_numeric:
        return left_value, right_value
    
    # String types can be compared with each other
    if left_type.is_string and right_type.is_string:
        return left_value, right_value
    
    # Boolean types can be compared with each other
    if left_type.is_boolean and right_type.is_boolean:
        return left_value, right_value
    
    # Null can only be compared with null
    if left_type.is_null and right_type.is_null:
        return left_value, right_value
    
    raise TypeError(f"Comparison operation '{op}' expects compatible types, but got {left_type.name} and {right_type.name}")


class Operation(JSONPath):
    def __init__(self, left, op, right):
        self.left = left
        self.op = OPERATOR_MAP[op]
        self.operator_symbol = op  # Store the original operator symbol
        self.right = right

    def infer_type(self, data) -> TypeInfo:
        """Infer the type information of the operation result"""
        results = self.find(data)
        if results:
            return get_type_info(results[0].value)
        return TypeInfo(name="unknown")

    def find(self, datum):
        result = []
        left_results = self.left.find(datum) if isinstance(self.left, JSONPath) else [DatumInContext.wrap(self.left)]
        right_results = self.right.find(datum) if isinstance(self.right, JSONPath) else [DatumInContext.wrap(self.right)]
        
        if left_results and right_results and len(left_results) == len(right_results):
            for l, r in zip(left_results, right_results):
                try:
                    l_val, r_val = l.value, r.value
                    
                    # Type checking based on operator
                    if self.operator_symbol in ('-', '*', '/'):
                        l_val, r_val = check_numeric_operands(l_val, r_val, self.operator_symbol)
                    elif self.operator_symbol == '+':
                        # '+' supports both numeric addition and string concatenation
                        if not ((isinstance(l_val, (int, float)) and isinstance(r_val, (int, float))) or \
                                (isinstance(l_val, str) and isinstance(r_val, str))):
                            left_type = get_type_info(l_val)
                            right_type = get_type_info(r_val)
                            raise TypeError(f"Addition operation '+' expects either two numbers or two strings, but got {left_type.name} and {right_type.name}")
                    elif self.operator_symbol in ('==', '!=', '<', '<=', '>', '>='):
                        l_val, r_val = check_comparison_operands(l_val, r_val, self.operator_symbol)
                        
                    # Apply operation and wrap result
                    result.append(DatumInContext.wrap(self.op(l_val, r_val)))
                except TypeError as e:
                    raise e  # Re-raise with proper error message
        elif len(left_results) != len(right_results):
            raise ValueError("Operation cannot be performed: left and right results have different lengths")
        
        return result
            else:
                return []
        elif isinstance(self.left, JSONPath):
            left = self.left.find(datum)
            for l in left:
                try:
                    l_val, r_val = l.value, self.right
                    if self.operator_symbol in ('-', '*', '/'):
                        l_val, r_val = check_numeric_operands(l_val, r_val, self.operator_symbol)
                    elif self.operator_symbol == '+':
                        if not ((isinstance(l_val, (int, float)) and isinstance(r_val, (int, float))) or \
                                (isinstance(l_val, str) and isinstance(r_val, str))):
                            raise TypeError(f"Addition operation '+' expects either two numbers or two strings, but got {get_type_name(l_val)} and {get_type_name(r_val)}")
                    result.append(self.op(l_val, r_val))
                except TypeError as e:
                    raise e
        elif isinstance(self.right, JSONPath):
            right = self.right.find(datum)
            for r in right:
                try:
                    l_val, r_val = self.left, r.value
                    if self.operator_symbol in ('-', '*', '/'):
                        l_val, r_val = check_numeric_operands(l_val, r_val, self.operator_symbol)
                    elif self.operator_symbol == '+':
                        if not ((isinstance(l_val, (int, float)) and isinstance(r_val, (int, float))) or \
                                (isinstance(l_val, str) and isinstance(r_val, str))):
                            raise TypeError(f"Addition operation '+' expects either two numbers or two strings, but got {get_type_name(l_val)} and {get_type_name(r_val)}")
                    result.append(self.op(l_val, r_val))
                except TypeError as e:
                    raise e
        else:
            try:
                l_val, r_val = self.left, self.right
                if self.operator_symbol in ('-', '*', '/'):
                    l_val, r_val = check_numeric_operands(l_val, r_val, self.operator_symbol)
                elif self.operator_symbol == '+':
                    if not ((isinstance(l_val, (int, float)) and isinstance(r_val, (int, float))) or \
                            (isinstance(l_val, str) and isinstance(r_val, str))):
                        raise TypeError(f"Addition operation '+' expects either two numbers or two strings, but got {get_type_name(l_val)} and {get_type_name(r_val)}")
                result.append(self.op(l_val, r_val))
            except TypeError as e:
                raise e
        return [DatumInContext.wrap(r) for r in result]

    def __repr__(self):
        return '%s(%r%s%r)' % (self.__class__.__name__, self.left, self.operator_symbol, self.right)

    def __str__(self):
        return '%s%s%s' % (self.left, self.operator_symbol, self.right)
