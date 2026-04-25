# MangoMadness/MangoMadness/__init__.py

__version__ = "0.1.0"

# Make important classes available directly
from .core.processor import DataProcessor
from .core.models import Result

# This allows: from MangoMadness import DataProcessor
__all__ = ["DataProcessor", "Result", "get_logger"]