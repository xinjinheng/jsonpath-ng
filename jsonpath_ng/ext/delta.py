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

from typing import Dict, List, Tuple, Any, Optional
from ..jsonpath import JSONPath, DatumInContext


class JSONDelta:
    """
    Represents the delta between two JSON objects
    """
    
    def __init__(self):
        self.added: List[Tuple[str, Any]] = []
        self.removed: List[Tuple[str, Any]] = []
        self.modified: List[Tuple[str, Any, Any]] = []  # (path, old_value, new_value)

    def add_added(self, path: str, value: Any):
        self.added.append((path, value))

    def add_removed(self, path: str, value: Any):
        self.removed.append((path, value))

    def add_modified(self, path: str, old_value: Any, new_value: Any):
        self.modified.append((path, old_value, new_value))

    def __bool__(self):
        return bool(self.added or self.removed or self.modified)

    def __repr__(self):
        return (f"JSONDelta(added={len(self.added)}, removed={len(self.removed)}, "
                f"modified={len(self.modified)})")

    def to_dict(self):
        return {
            "added": self.added,
            "removed": self.removed,
            "modified": self.modified
        }


def calculate_delta(old_data: Any, new_data: Any, path_prefix: str = "$") -> JSONDelta:
    """
    Calculate the delta between two JSON objects
    
    Args:
        old_data: Old JSON object
        new_data: New JSON object
        path_prefix: Path prefix for the delta paths
        
    Returns:
        JSONDelta object with the differences
    """
    delta = JSONDelta()
    _compare(old_data, new_data, path_prefix, delta)
    return delta


def _compare(old: Any, new: Any, path: str, delta: JSONDelta):
    """
    Recursively compare two JSON values and record differences
    """
    # Check if types are different
    if type(old) != type(new):
        delta.add_modified(path, old, new)
        return
    
    # Handle dictionaries
    if isinstance(old, dict):
        old_keys = set(old.keys())
        new_keys = set(new.keys())
        
        # Removed keys
        for key in old_keys - new_keys:
            delta.add_removed(f"{path}.{key}", old[key])
        
        # Added keys
        for key in new_keys - old_keys:
            delta.add_added(f"{path}.{key}", new[key])
        
        # Modified keys
        for key in old_keys & new_keys:
            new_path = f"{path}.{key}"
            _compare(old[key], new[key], new_path, delta)
        
        return
    
    # Handle lists
    if isinstance(old, list):
        max_len = max(len(old), len(new))
        
        for idx in range(max_len):
            if idx < len(old) and idx < len(new):
                # Both have this index - compare
                new_path = f"{path}[{idx}]"
                _compare(old[idx], new[idx], new_path, delta)
            elif idx < len(old):
                # Removed from new
                delta.add_removed(f"{path}[{idx}]", old[idx])
            else:
                # Added in new
                delta.add_added(f"{path}[{idx}]", new[idx])
        
        return
    
    # Handle scalar values
    if old != new:
        delta.add_modified(path, old, new)


class IncrementalJSONPath(JSONPath):
    """
    JSONPath implementation that supports incremental updates
    """
    
    def __init__(self, jsonpath: JSONPath):
        self.jsonpath = jsonpath
        self.last_results = None  # Cache of last results
        self.last_data = None  # Cache of last data

    def find(self, data) -> List[DatumInContext]:
        """
        Execute JSONPath, caching results for incremental updates
        """
        results = self.jsonpath.find(data)
        self.last_results = results
        self.last_data = data
        return results

    def incremental_find(self, new_data, delta: JSONDelta) -> List[DatumInContext]:
        """
        Perform incremental find based on the delta from last_data to new_data
        
        Args:
            new_data: New JSON data
            delta: Delta between last_data and new_data
            
        Returns:
            Updated results if delta affects the JSONPath, otherwise cached results
        """
        if self.last_data is None or self.last_results is None:
            # No cache - full find
            return self.find(new_data)
        
        # Check if delta affects the JSONPath
        if self._is_delta_affecting(delta):
            # Re-execute full find
            return self.find(new_data)
        else:
            # Return cached results
            return self.last_results.copy()

    def _is_delta_affecting(self, delta: JSONDelta) -> bool:
        """
        Check if the delta affects the JSONPath expression
        
        This is a simplified implementation - in real scenario, we would need to
        analyze the JSONPath structure and compare with delta paths
        """
        # For simplicity, always re-execute if there are any changes
        # In a real implementation, we would analyze the JSONPath AST
        # to determine if the changed paths affect the expression
        return bool(delta)

    def __repr__(self):
        return f"IncrementalJSONPath(jsonpath={repr(self.jsonpath)})"

    def __str__(self):
        return f"incremental({str(self.jsonpath)})"


def incremental(jsonpath: JSONPath) -> IncrementalJSONPath:
    """
    Create an incremental JSONPath executor
    
    Args:
        jsonpath: JSONPath expression to wrap
        
    Returns:
        IncrementalJSONPath instance
    """
    return IncrementalJSONPath(jsonpath)
