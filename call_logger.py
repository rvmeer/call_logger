import os
import time
import functools
import inspect
import logging
from typing import Any, Dict, Optional, Callable
import json

def _log_call(
    logger: Optional[logging.Logger],
    function_name: str,
    module: str,
    args: Dict[str, Any],
    result: Any,
    duration_ms: float,
    level: int = logging.DEBUG
):
    """Log the function call as a JSON message"""
    log_entry = {
        "function": function_name,
        "module": module,
        "args": args,
        "result": result,
        "duration_ms": duration_ms
    }

    # Format the log entry as a valid JSON string
    log_entry_str: str = json.dumps(log_entry)
    
    # Log the entry
    if logger is not None:
        logger.log(level, log_entry_str)


def logged(
    logger: Optional[logging.Logger] = None,
    enabled_when: Optional[str] = None,
    level: Optional[int] = logging.DEBUG,
    include_result: bool = True,
    include_duration: bool = True
):
    """
    Decorator that logs function calls.
    
    Args:
        logger: Custom logger instance (uses default if None)
        enabled_when: Environment variable name to check (logs only if set)
        include_result: Whether to log the return value
        include_duration: Whether to log execution duration
    
    Usage:
        @logged()
        def my_function(a, b):
            return a + b
        
        @logged(enabled_when='DEBUG_MODE')
        def debug_function():
            pass
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Check if logging is enabled
            if enabled_when and not os.getenv(enabled_when):
                return func(*args, **kwargs)
            
            # Extract function arguments
            sig = inspect.signature(func)
            bound_args = sig.bind(*args, **kwargs)
            bound_args.apply_defaults()
            args_dict = dict(bound_args.arguments)

            # Execute function with timing
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                duration_ms = (time.time() - start_time) * 1000 if include_duration else 0
                
                # Log the call
                _log_call(
                    logger,
                    function_name=func.__name__,
                    module=func.__module__,
                    args=args_dict,
                    result=result if include_result else "<not_logged>",
                    duration_ms=duration_ms,
                    level=level or logging.DEBUG
                )
                
                return result
            except Exception as e:
                duration_ms = (time.time() - start_time) * 1000 if include_duration else 0
                
                # Log the exception
                _log_call(
                    logger,
                    function_name=func.__name__,
                    args=args_dict,
                    result={"error": str(e), "type": type(e).__name__},
                    duration_ms=duration_ms,
                    level=level or logging.DEBUG
                )
                raise
        
        return wrapper
    return decorator

