import logging
from call_logger import logged

logger = logging.getLogger(__name__)


@logged(logger)
def module_function(name: str) -> str:
    return f"Hello from module, {name}!"