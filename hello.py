# test_hello.py
from MangoMadness import DataProcessor
from MangoMadness.core.models import Result

def main():
    print("🚀 MangoMadness - Hello World Test\n")
    
    # Create processor
    processor = DataProcessor()
    
    # Test data
    test_data = {
        "message": "hello world",
        "fruit": "mango",
        "mood": "madness"
    }
    
    # Process the data
    result: Result = processor.process(test_data)
    
    print("✅ Success:", result.success)
    print("📊 Result Data:", result.data)
    print("💬 Message:", result.message)

if __name__ == "__main__":
    main()
