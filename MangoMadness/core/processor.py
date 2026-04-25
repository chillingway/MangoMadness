from .models import Result

class DataProcessor:
    """Main processing class"""

    def __init__(self, api_key: str = None):
        self.api_key = api_key
        print("MangoMadness DataProcessor initialized")

    def process(self, data: dict) -> Result:
        try:
            processed = {k: str(v).upper() if isinstance(v, str) else v for k, v in data.items()}
            return Result(
                success=True,
                data=processed,
                message="Successfully processed by MangoMadness"
            )
        except Exception as e:
            print(f"Error: {e}")
            return Result(success=False, error=str(e))
