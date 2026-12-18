
from App.Services.test_case_generator import generate_test_cases

changed_method = "GetData"

changed_file = "item-service/src/main/java/com/example/service/ItemService.java"

dependencies = [
    {
        "filename": "item-service/src/main/java/com/example/controller/ItemController.java",
        "method_called": "GetData",
        "occurrences": 1
    }
]

result = generate_test_cases(
    changed_method,
    changed_file,
    dependencies
)

print("\n========== AI GENERATED TEST CASES ==========\n")

print(result)