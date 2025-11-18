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

from typing import Dict, List, Any, Optional, Union
from jsonschema import Draft7Validator, ValidationError

# Type constants
type_null = "null"
type_boolean = "boolean"
type_integer = "integer"
type_float = "number"
type_string = "string"
type_array = "array"
type_object = "object"

def infer_schema(value: Any) -> Dict[str, Any]:
    """
    Infer JSONSchema from a JSON value
    
    Args:
        value: JSON value to infer schema from
        
    Returns:
        JSONSchema dictionary
    """
    if value is None:
        return {"type": type_null}
    elif isinstance(value, bool):
        return {"type": type_boolean}
    elif isinstance(value, int):
        return {"type": type_integer}
    elif isinstance(value, float):
        return {"type": type_float}
    elif isinstance(value, str):
        return {"type": type_string}
    elif isinstance(value, list):
        if not value:
            return {"type": type_array, "items": {}}
        # Infer items schema
        items_schema = infer_schema(value[0])
        for item in value[1:]:
            item_schema = infer_schema(item)
            items_schema = merge_schemas(items_schema, item_schema)
        return {"type": type_array, "items": items_schema}
    elif isinstance(value, dict):
        properties = {}
        for key, val in value.items():
            properties[key] = infer_schema(val)
        return {"type": type_object, "properties": properties}
    else:
        raise ValueError(f"Unsupported type: {type(value).__name__}")

def merge_schemas(schema1: Dict[str, Any], schema2: Dict[str, Any]) -> Dict[str, Any]:
    """
    Merge two JSONSchemas into one
    
    Args:
        schema1: First JSONSchema
        schema2: Second JSONSchema
        
    Returns:
        Merged JSONSchema
    """
    merged = {}
    
    # Handle types
    if "type" in schema1 or "type" in schema2:
        type1 = schema1.get("type")
        type2 = schema2.get("type")
        
        if type1 == type2:
            merged["type"] = type1
        else:
            # Create union type
            types = set()
            if isinstance(type1, list):
                types.update(type1)
            else:
                types.add(type1)
            if isinstance(type2, list):
                types.update(type2)
            else:
                types.add(type2)
            merged["type"] = list(types)
    
    # Handle properties (for objects)
    if "properties" in schema1 or "properties" in schema2:
        properties1 = schema1.get("properties", {})
        properties2 = schema2.get("properties", {})
        merged_properties = {}
        
        # Merge existing properties
        for key in set(properties1.keys()) | set(properties2.keys()):
            if key in properties1 and key in properties2:
                merged_properties[key] = merge_schemas(properties1[key], properties2[key])
            elif key in properties1:
                merged_properties[key] = properties1[key]
            else:
                merged_properties[key] = properties2[key]
        
        merged["properties"] = merged_properties
    
    # Handle items (for arrays)
    if "items" in schema1 or "items" in schema2:
        items1 = schema1.get("items", {})
        items2 = schema2.get("items", {})
        merged["items"] = merge_schemas(items1, items2)
    
    return merged

def validate_type(value: Any, expected_type: str, schema: Optional[Dict[str, Any]] = None) -> bool:
    """
    Validate that a value matches the expected type
    
    Args:
        value: Value to validate
        expected_type: Expected type
        schema: JSONSchema to validate against (optional)
        
    Returns:
        True if valid, False otherwise
    """
    if schema:
        # Use JSONSchema validator if schema provided
        try:
            Draft7Validator(schema).validate(value)
            return True
        except ValidationError:
            return False
    
    # Basic type checking
    if expected_type == type_null:
        return value is None
    elif expected_type == type_boolean:
        return isinstance(value, bool)
    elif expected_type == type_integer:
        return isinstance(value, int)
    elif expected_type == type_float:
        return isinstance(value, float)
    elif expected_type == type_string:
        return isinstance(value, str)
    elif expected_type == type_array:
        return isinstance(value, list)
    elif expected_type == type_object:
        return isinstance(value, dict)
    else:
        return False

def promote_types(value1: Any, value2: Any) -> tuple[Any, Any]:
    """
    Promote values to compatible types for arithmetic operations
    
    Args:
        value1: First value
        value2: Second value
        
    Returns:
        Tuple of promoted values
    """
    type1 = type(value1).__name__
    type2 = type(value2).__name__
    
    # Both are integers - promote to float if needed
    if type1 == "int" and type2 == "int":
        return value1, value2
    
    # One is int, one is float - promote int to float
    if (type1 == "int" and type2 == "float") or (type1 == "float" and type2 == "int"):
        return float(value1), float(value2)
    
    # Both are strings - no promotion needed
    if type1 == "str" and type2 == "str":
        return value1, value2
    
    # Both are boolean - treat as 0 and 1
    if type1 == "bool" and type2 == "bool":
        return int(value1), int(value2)
    
    # Boolean and numeric - promote boolean to int
    if (type1 == "bool" and type2 in ("int", "float")) or (type2 == "bool" and type1 in ("int", "float")):
        return int(value1) if type1 == "bool" else value1, int(value2) if type2 == "bool" else value2
    
    # Default - return as is
    return value1, value2

def infer_type(value: Any) -> str:
    """
    Infer the type of a JSON value
    
    Args:
        value: JSON value to infer type from
        
    Returns:
        Type name
    """
    if value is None:
        return type_null
    elif isinstance(value, bool):
        return type_boolean
    elif isinstance(value, int):
        return type_integer
    elif isinstance(value, float):
        return type_float
    elif isinstance(value, str):
        return type_string
    elif isinstance(value, list):
        return type_array
    elif isinstance(value, dict):
        return type_object
    else:
        return type(value).__name__