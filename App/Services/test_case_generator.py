from langchain_ollama import ChatOllama
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
import json


# 1. Initialize Ollama LLM
llm = ChatOllama(
    model="qwen2.5:3b",
    temperature=0.2
)


# 2. Create Prompt Template
prompt = PromptTemplate(
    input_variables=[
        "changed_method",
        "changed_file",
        "method_code",
        "dependencies"
    ],

    template="""
You are an expert Java software testing engineer.

Analyze the actual Java method implementation provided below.

Changed Method:
{changed_method}

Changed File:
{changed_file}

Actual Java Method Code:
{method_code}

Dependent Files:
{dependencies}

Generate exactly 5 meaningful test scenarios.

IMPORTANT RULES:

1. Analyze the actual Java method implementation.
2. Generate tests only for functionality present in the code.
3. Do not invent features that are not implemented.
4. Consider boundary conditions and invalid inputs.
5. Consider filtering, sorting and exception handling.
6. Every test must relate to the actual Java implementation.
7. Do not generate duplicate test scenarios.

For each test case, provide:
- test_case_id
- scenario
- expected_result
- priority (High, Medium, Low)

Return ONLY valid JSON.

Required format:

{{
    "test_cases": [
        {{
            "test_case_id": "TC001",
            "scenario": "Verify items are sorted by distance",
            "expected_result": "Nearest item should appear first",
            "priority": "High"
        }}
    ]
}}
"""
)


# 3. Output Parser
parser = StrOutputParser()


# 4. Create LangChain
test_case_chain = prompt | llm | parser


# 5. Generate Test Cases
def generate_test_cases(
    changed_method,
    changed_file,
    method_code,
    dependencies
):

    response = test_case_chain.invoke({

        "changed_method": changed_method,

        "changed_file": changed_file,

        "method_code": method_code,

        "dependencies": json.dumps(
            dependencies,
            indent=2
        )

    })

    try:

        result = json.loads(response)

        return result

    except json.JSONDecodeError:

        return {
            "error": "LLM returned invalid JSON",
            "raw_response": response
        }