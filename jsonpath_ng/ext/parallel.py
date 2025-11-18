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

import concurrent.futures
from typing import List, Optional, Callable, Any
from ..jsonpath import JSONPath, DatumInContext


class ParallelExecutionError(Exception):
    """Exception raised for parallel execution errors"""
    pass


class ParallelJSONPath(JSONPath):
    """Parallel execution wrapper for JSONPath expressions"""
    
    def __init__(self, jsonpath: JSONPath, max_workers: Optional[int] = None, 
                 chunk_size: int = 100):
        """
        Initialize a parallel JSONPath executor.
        
        Args:
            jsonpath: The JSONPath expression to execute in parallel
            max_workers: Maximum number of threads to use (default: None = os.cpu_count())
            chunk_size: Number of items to process per thread for array operations
        """
        self.jsonpath = jsonpath
        self.max_workers = max_workers
        self.chunk_size = chunk_size

    def find(self, data) -> List[DatumInContext]:
        """
        Execute the JSONPath expression in parallel.
        
        For array operations, the array is split into chunks and processed in parallel.
        For other operations, falls back to sequential execution.
        """
        # Check if data is an array - if so, process in parallel
        if isinstance(data, list):
            return self._parallel_find_array(data)
        else:
            # Fall back to sequential execution for non-array data
            return self.jsonpath.find(data)

    def _parallel_find_array(self, data: list) -> List[DatumInContext]:
        """
        Process an array in parallel
        """
        if not data:
            return []
        
        # Split data into chunks
        chunks = self._split_into_chunks(data)
        
        # Execute each chunk in parallel
        results = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit tasks for each chunk
            future_to_chunk = {
                executor.submit(self._process_chunk, chunk, idx): (idx, chunk)
                for idx, chunk in enumerate(chunks)
            }
            
            # Collect results
            for future in concurrent.futures.as_completed(future_to_chunk):
                try:
                    chunk_results = future.result()
                    results.extend(chunk_results)
                except Exception as e:
                    idx, chunk = future_to_chunk[future]
                    raise ParallelExecutionError(f"Error processing chunk {idx}: {str(e)}") from e
        
        return results

    def _split_into_chunks(self, data: list) -> List[list]:
        """
        Split data into chunks of size chunk_size
        """
        if self.chunk_size <= 0:
            return [data]
            
        chunks = []
        for i in range(0, len(data), self.chunk_size):
            chunks.append(data[i:i+self.chunk_size])
        return chunks

    def _process_chunk(self, chunk: list, chunk_idx: int) -> List[DatumInContext]:
        """
        Process a single chunk of data
        """
        results = []
        for item_idx, item in enumerate(chunk):
            # Execute JSONPath on item
            item_results = self.jsonpath.find(item)
            
            # Adjust context to include original array index
            original_idx = chunk_idx * self.chunk_size + item_idx
            for result in item_results:
                # Create a new context that preserves the original array structure
                if result.context is not None and hasattr(result.context, 'value') and isinstance(result.context.value, list):
                    # Context already has array information
                    adjusted_result = result
                else:
                    # Create a new context with array index
                    from ..jsonpath import DatumInContext
                    adjusted_result = DatumInContext(
                        value=result.value,
                        path=result.path,
                        context=result.context  # Preserve original context
                    )
                results.append(adjusted_result)
        
        return results

    def __repr__(self):
        return f"ParallelJSONPath(jsonpath={repr(self.jsonpath)}, max_workers={self.max_workers}, chunk_size={self.chunk_size})"

    def __str__(self):
        return f"parallel({str(self.jsonpath)})"


def parallelize(jsonpath: JSONPath, max_workers: Optional[int] = None, 
                chunk_size: int = 100) -> ParallelJSONPath:
    """
    Create a parallel JSONPath executor
    
    Args:
        jsonpath: JSONPath expression to execute in parallel
        max_workers: Maximum number of threads
        chunk_size: Chunk size for array processing
        
    Returns:
        ParallelJSONPath instance
    """
    return ParallelJSONPath(jsonpath, max_workers, chunk_size)
