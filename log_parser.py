"""
2025-09-05 08:47:48,126 - __main__ - INFO - Starting example usage of logged decorator
2025-09-05 08:47:48,126 - __main__ - DEBUG - {'function': 'my_method', 'args': {'name': 'World'}, 'result': 'Hello, World!', 'duration_ms': 0.0011920928955078125}
2025-09-05 08:47:48,126 - my_module - DEBUG - {'function': 'module_function', 'args': {'name': 'Alice'}, 'result': 'Hello from module, Alice!', 'duration_ms': 0.0}
2025-09-05 08:47:48,126 - __main__ - INFO - Finished example usage of logged decorator
"""

def get_function_calls(log_file_path: str) -> list[dict]:
    """
    For every logline that contains json with a 'function' object in it, extract the function name, args, result and duration_ms.
    Also include the logger name.
    Ignore all other log lines.

    Note that the log line starts with a date, so if a log line is multiline then take care of that.
    """
    import json
    import re

    function_calls = []
    with open(log_file_path, 'r') as f:
        log_content = f.read()

    # Split log content into lines, taking care of multiline log entries
    log_lines = re.split(r'(?=\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3} - )', log_content)

    for line in log_lines:
        try:
            # Extract the JSON part of the log line
            json_part = line.split(' - ', 3)[-1]
            log_entry = json.loads(json_part)
            if 'function' in log_entry:
                function_calls.append({
                    'function': log_entry.get('function'),
                    'module': log_entry.get('module'),
                    'args': log_entry.get('args'),
                    'result': log_entry.get('result'),
                    'duration_ms': log_entry.get('duration_ms')
                })
        except (json.JSONDecodeError, IndexError):
            continue  # Ignore lines that are not valid JSON or don't have the expected format

    return function_calls

class LogInfo:
    def __init__(self, log_file_path: str):
        self.log_file_path = log_file_path
        self.function_calls = get_function_calls(log_file_path)

    def assert_function_called(self, function_name: str) -> bool:
        """
        Check if a specific function was called.
        If the function name is like module.function then check both module and function name.
        """
        for call in self.function_calls:
            if '.' in function_name:
                module, func = function_name.split('.', 1)
                if call['function'] == func and call['module'] == module:
                    return True
            else:
                if call['function'] == function_name:
                    return True
        return False
    
    def assert_function_called_before(self, function_name_1: str, function_name_2: str) -> bool:
        """
        Check if function_name_1 was called before function_name_2.
        If the function name is like module.function then check both module and function name.
        """
        index_1 = index_2 = -1
        for i, call in enumerate(self.function_calls):
            if '.' in function_name_1:
                module, func = function_name_1.split('.', 1)
                if call['function'] == func and call['module'] == module and index_1 == -1:
                    index_1 = i
            else:
                if call['function'] == function_name_1 and index_1 == -1:
                    index_1 = i
            if '.' in function_name_2:
                module, func = function_name_2.split('.', 1)
                if call['function'] == func and call['module'] == module and index_2 == -1:
                    index_2 = i
            else:
                if call['function'] == function_name_2 and index_2 == -1:
                    index_2 = i
        return 0 <= index_1 < index_2

if __name__ == "__main__":
    import os
    log_file = os.path.join('logs', 'log_test.log')
    
    log_info = LogInfo(log_file)
    print(f"Function calls found in log: {log_info.function_calls}")

    assert log_info.assert_function_called('my_method'), "my_method was not called"
    assert log_info.assert_function_called('my_module.module_function'), "module_function was not called"
    assert log_info.assert_function_called_before('my_method', 'my_module.module_function'), "my_method was not called before module_function"