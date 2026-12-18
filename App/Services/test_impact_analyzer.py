
from langchain_ollama import ChatOllama
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
import json


# 1. Initialize Ollama
llm = ChatOllama(
    model="qwen2.5:3b",
    temperature=0.1
)


# 2. Create Prompt
prompt = PromptTemplate(
    input_variables=[
        "changed_method",
        "changed_file",
        "test_cases",
        "dependencies"
    ],

    template="""
You are an expert software testing engineer.

Analyze the impact of a Java code change on the generated test cases.

Changed Method:
{changed_method}

Changed File:
{changed_file}

Dependencies:
{dependencies}

Generated Test Cases:
{test_cases}

IMPORTANT RULES:

1. Analyze EVERY generated test case.
2. Return exactly one impact result for each test case.
3. Do not skip any test case.
4. Preserve the original test_case_id.
5. Do not generate additional test cases.
6. Assign an impact level: High, Medium, or Low.
7. Explain the reason for each impact level.
8. Decide whether each test should execute: Yes or No.
9. Consider the actual changed method and its dependencies.
10. Do not assume unrelated functionality is affected.

Impact guidelines:

High:
The test directly verifies the changed functionality.

Medium:
The test verifies functionality that may be indirectly affected.

Low:
The test verifies functionality with little or no connection
to the code change.

Return ONLY valid JSON.

Required format:

{{
    "impact_analysis": [
        {{
            "test_case_id": "TC001",
            "impact_level": "High",
            "reason": "Directly affected by the code change",
            "should_execute": "Yes"
        }}
    ]
}}
"""
)


# 3. Create Chain
chain = prompt | llm | StrOutputParser()


# 4. Analyze Test Impact
def analyze_test_impact(
    changed_method,
    changed_file,
    test_cases,
    dependencies
):

    if isinstance(test_cases, dict) and "error" in test_cases:
        return {
            "error": "Cannot analyze invalid test cases",
            "details": test_cases
        }

    response = chain.invoke({

        "changed_method": changed_method,

        "changed_file": changed_file,

        "test_cases": json.dumps(
            test_cases,
            indent=2
        ),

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
            "error": "AI returned invalid JSON",
            "raw_response": response
        }
