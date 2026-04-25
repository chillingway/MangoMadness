from dataclasses import dataclass
from typing import Dict, Any, Optional

@dataclass
class Result:
    success: bool
    data: Dict[str, Any] = None
    message: str = ""
    error: Optional[str] = None
