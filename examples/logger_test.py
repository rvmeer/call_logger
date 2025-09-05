from call_logger import logged
import logging
import os
from my_module import module_function

# Configure logging for the console with a good format
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# Log also to logs/log_test.log and ensure the folder exists
if not os.path.exists('logs'):
    os.makedirs('logs')
file_handler = logging.FileHandler('logs/log_test.log')
file_handler.setLevel(logging.DEBUG)
file_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
logging.getLogger().addHandler(file_handler)

os.environ['DEBUG_MODE'] = '1'  # Enable logging by setting the environment variable

logger = logging.getLogger(__name__)

@logged(logger, enabled_when='DEBUG_MODE')
def my_method(name: str) -> str:
    return f"Hello, {name}!"

if __name__ == "__main__":
    logger.info("Starting example usage of logged decorator")
    my_method("World")
    module_function("Alice")
    logger.info("Finished example usage of logged decorator")