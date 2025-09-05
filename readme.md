# Call logger

## Introduction

The call_logger enables you application to log annotated function calls to a file.

This way you can asset on functions being called, even if they are called in another process or
thread.

## Example

```
import logging
import os
from my_module import module_function

from call_logger import logged

os.environ['DEBUG_MODE'] = '1'  # Enable logging by setting the environment variable

# Configure logging for the console with a good format
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# Log also to logs/log_test.log and ensure the folder exists
if not os.path.exists('logs'):
    os.makedirs('logs')
file_handler = logging.FileHandler('logs/log_test.log')
file_handler.setLevel(logging.DEBUG)
file_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
logging.getLogger().addHandler(file_handler)

logger = logging.getLogger(__name__)

@logged(logger, enabled_when='DEBUG_MODE')
def my_method(name: str) -> str:
    return f"Hello, {name}!"

if __name__ == "__main__":
    logger.info("Starting example usage of logged decorator")
    my_method("World")
    module_function("Alice")
    logger.info("Finished example usage of logged decorator")
```

Make sure you configure the Python logger to log to a file. Then you can use
the log_parser to parser your logfile and assets on function calls:

```
import os
from log_parser import LogInfo

log_file = os.path.join('logs', 'log_test.log')
log_info = LogInfo(log_file)
print(f"Function calls found in log: {log_info.function_calls}")

assert log_info.assert_function_called('my_method'), "my_method was not called"
assert log_info.assert_function_called('my_module.module_function'), "module_function was not called"
assert log_info.assert_function_called_before('my_method', 'my_module.module_function'), "my_method was not called before module_function"
```
