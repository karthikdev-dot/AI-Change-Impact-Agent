import os
import time
import base64
import requests

from dotenv import load_dotenv

from App.Services.code_analyzer import (
    analyze_changed_file,
    extract_method_code
)

from App.Services.dependency_analyzer import (
    analyze_dependencies
)

from App.Services.test_case_generator import (
    generate_test_cases
)

from App.Services.test_impact_analyzer import (
    analyze_test_impact
)

from App.Services.test_runner import run_java_tests


# --------------------------------------------------
# 1. Load Environment Variables
# --------------------------------------------------

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_OWNER = os.getenv("GITHUB_OWNER")
GITHUB_REPO = os.getenv("GITHUB_REPO")

BASE_URL = "https://api.github.com"


# --------------------------------------------------
# 2. GitHub Headers
# --------------------------------------------------

def get_headers():

    return {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }


# --------------------------------------------------
# 3. Get Repository Details
# --------------------------------------------------

def get_repository():

    url = f"{BASE_URL}/repos/{GITHUB_OWNER}/{GITHUB_REPO}"

    response = requests.get(
        url,
        headers=get_headers(),
        timeout=30
    )

    if response.status_code == 200:
        return response.json()

    return {
        "error": "Unable to fetch repository",
        "status_code": response.status_code,
        "message": response.text
    }


# --------------------------------------------------
# 4. Get Pull Requests
# --------------------------------------------------

def get_pull_requests():

    url = f"{BASE_URL}/repos/{GITHUB_OWNER}/{GITHUB_REPO}/pulls"

    response = requests.get(
        url,
        headers=get_headers(),
        params={"state": "all"},
        timeout=30
    )

    if response.status_code == 200:
        return response.json()

    return {
        "error": "Unable to fetch pull requests",
        "status_code": response.status_code,
        "message": response.text
    }


# --------------------------------------------------
# 5. Get Files Changed in a Pull Request
# --------------------------------------------------

def get_pull_request_files(pull_number):

    url = (
        f"{BASE_URL}/repos/{GITHUB_OWNER}/"
        f"{GITHUB_REPO}/pulls/{pull_number}/files"
    )

    response = requests.get(
        url,
        headers=get_headers(),
        timeout=30
    )

    if response.status_code == 200:
        return response.json()

    return {
        "error": "Unable to fetch pull request files",
        "status_code": response.status_code,
        "message": response.text
    }


# --------------------------------------------------
# 6. Analyze Pull Request
# --------------------------------------------------

def analyze_pull_request(pull_number):

    files = get_pull_request_files(pull_number)

    if isinstance(files, dict) and "error" in files:
        return files

    results = []

    for file in files:

        filename = file.get("filename", "")
        patch = file.get("patch", "")

        analysis = analyze_changed_file(
            filename,
            patch
        )

        if analysis["changed_methods"]:

            results.append({
                "changed_file": filename,
                "changed_methods": analysis["changed_methods"]
            })

    return {
        "pull_number": pull_number,
        "total_files_analyzed": len(results),
        "results": results
    }


# --------------------------------------------------
# 7. Download Java Files from Pull Request
# --------------------------------------------------

def get_pull_request_java_files(pull_number):

    pr_url = (
        f"{BASE_URL}/repos/{GITHUB_OWNER}/"
        f"{GITHUB_REPO}/pulls/{pull_number}"
    )

    pr_response = requests.get(
        pr_url,
        headers=get_headers(),
        timeout=30
    )

    if pr_response.status_code != 200:
        return []

    pr_data = pr_response.json()

    head_sha = pr_data["head"]["sha"]

    commit_url = (
        f"{BASE_URL}/repos/{GITHUB_OWNER}/"
        f"{GITHUB_REPO}/commits/{head_sha}"
    )

    commit_response = requests.get(
        commit_url,
        headers=get_headers(),
        timeout=30
    )

    if commit_response.status_code != 200:
        return []

    commit_data = commit_response.json()

    tree_sha = commit_data["commit"]["tree"]["sha"]

    tree_url = (
        f"{BASE_URL}/repos/{GITHUB_OWNER}/"
        f"{GITHUB_REPO}/git/trees/{tree_sha}?recursive=1"
    )

    tree_response = requests.get(
        tree_url,
        headers=get_headers(),
        timeout=30
    )

    if tree_response.status_code != 200:
        return []

    tree_data = tree_response.json()

    java_files = []

    for item in tree_data.get("tree", []):

        if (
            item.get("type") == "blob"
            and item.get("path", "").endswith(".java")
        ):

            blob_url = (
                f"{BASE_URL}/repos/{GITHUB_OWNER}/"
                f"{GITHUB_REPO}/git/blobs/{item['sha']}"
            )

            blob_response = requests.get(
                blob_url,
                headers=get_headers(),
                timeout=30
            )

            if blob_response.status_code != 200:
                continue

            blob_data = blob_response.json()

            content = base64.b64decode(
                blob_data["content"]
            ).decode("utf-8", errors="replace")

            java_files.append({
                "filename": item["path"],
                "content": content
            })

    return java_files


# --------------------------------------------------
# 8. Analyze Dependencies
# --------------------------------------------------

def analyze_pull_request_dependencies(pull_number):

    pr_analysis = analyze_pull_request(pull_number)

    if "error" in pr_analysis:
        return pr_analysis

    java_files = get_pull_request_java_files(pull_number)

    results = []

    for item in pr_analysis["results"]:

        changed_file = item["changed_file"]

        changed_methods = item["changed_methods"]

        for changed_method in changed_methods:

            other_java_files = [
                file for file in java_files
                if file["filename"] != changed_file
            ]

            dependency_result = analyze_dependencies(
                changed_method,
                other_java_files
            )

            results.append({
                "changed_file": changed_file,
                "dependency_analysis": dependency_result
            })

    return {
        "pull_number": pull_number,
        "total_methods_analyzed": len(results),
        "results": results
    }


# --------------------------------------------------
# 9. Generate Final Risk Report
# --------------------------------------------------
def generate_final_report(generated_results, test_execution):

    high = 0
    medium = 0
    low = 0

    # Read impact analysis from generated results
    for result in generated_results:

        impact_data = result.get("impact_analysis", {})

        impact_list = impact_data.get("impact_analysis", [])

        for item in impact_list:

            level = item.get("impact_level", "").lower()

            if level == "high":
                high += 1

            elif level == "medium":
                medium += 1

            elif level == "low":
                low += 1

    # Read Maven test results
    summary = test_execution.get("summary", {})

    total_tests = summary.get("total_tests", 0)
    passed = summary.get("passed", 0)
    failed = summary.get("failed", 0)
    errors = summary.get("errors", 0)
    skipped = summary.get("skipped", 0)

    # Calculate overall risk
    if failed > 0 or errors > 0:
        overall_risk = "High"

    elif high > 0:
        overall_risk = "Medium"

    else:
        overall_risk = "Low"

    # Recommendation
    if overall_risk == "High":
        recommendation = "Investigate failed tests and review high-impact changes."

    elif overall_risk == "Medium":
        recommendation = "Review high-impact changes and generated test scenarios."

    else:
        recommendation = "No major risks detected in the available test results."

    return {
        "overall_risk": overall_risk,

        "code_impact": {
            "high": high,
            "medium": medium,
            "low": low
        },

        "test_execution_summary": {
            "total_tests": total_tests,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "skipped": skipped
        },

        "recommendation": recommendation
    }


# --------------------------------------------------
# 10. Complete Pull Request Analysis
# --------------------------------------------------

def generate_pull_request_test_cases(pull_number: int):

    total_start = time.time()

    print("\n========== EXECUTION TIME ==========")

    # Step 1: Fetch changed PR files once

    start = time.time()

    pr_files = get_pull_request_files(pull_number)

    if isinstance(pr_files, dict) and "error" in pr_files:
        return pr_files

    # Step 2: Download Java source files once

    java_files = get_pull_request_java_files(pull_number)

    download_time = time.time() - start

    print(
        "GitHub data download:",
        round(download_time, 2),
        "seconds"
    )

    # Create Java file lookup

    java_file_map = {
        file["filename"]: file
        for file in java_files
    }

    # Step 3: Analyze changed methods

    start = time.time()

    changed_methods_list = []

    for file in pr_files:

        filename = file.get("filename", "")

        patch = file.get("patch", "")

        analysis = analyze_changed_file(
            filename,
            patch
        )

        if analysis["changed_methods"]:

            for method in analysis["changed_methods"]:

                changed_methods_list.append({
                    "changed_file": filename,
                    "changed_method": method
                })

    # Step 4: Analyze dependencies using downloaded files

    dependency_results = []

    for item in changed_methods_list:

        changed_file = item["changed_file"]

        changed_method = item["changed_method"]

        other_java_files = [
            file for file in java_files
            if file["filename"] != changed_file
        ]

        dependency_result = analyze_dependencies(
            changed_method,
            other_java_files
        )

        dependency_results.append({
            "changed_file": changed_file,
            "dependency_analysis": dependency_result
        })

    dependency_time = time.time() - start

    print(
        "Dependency analysis:",
        round(dependency_time, 2),
        "seconds"
    )

    # Step 5: Generate test cases and analyze impact

    results = []

    for item in dependency_results:

        changed_file = item["changed_file"]

        analysis = item["dependency_analysis"]

        changed_method = analysis["target_method"]

        dependencies = analysis["dependencies"]

        source_file = java_file_map.get(changed_file)

        if source_file is None:

            print("Source file not found:", changed_file)

            continue

        method_code = extract_method_code(
            source_file["content"],
            changed_method
        )

        if method_code is None:

            print("Method extraction failed:", changed_method)

            continue

        # Generate AI test cases

        start = time.time()

        test_cases = generate_test_cases(
            changed_method,
            changed_file,
            method_code,
            dependencies
        )

        print(
            "AI test generation:",
            round(time.time() - start, 2),
            "seconds"
        )

        # Analyze test impact

        start = time.time()

        impact_analysis = analyze_test_impact(
            changed_method,
            changed_file,
            test_cases,
            dependencies
        )

        print(
            "AI impact analysis:",
            round(time.time() - start, 2),
            "seconds"
        )

        results.append({
            "changed_file": changed_file,
            "changed_method": changed_method,
            "method_code": method_code,
            "test_cases": test_cases,
            "impact_analysis": impact_analysis
        })

    # Step 6: Execute Maven tests

    print("\n========== MAVEN TEST EXECUTION ==========")

    project_path = os.getenv("LOCAL_PROJECT_PATH")

    if project_path:

        test_execution = run_java_tests(project_path)

        print(
            "Test status:",
            test_execution["status"]
        )

    else:

        test_execution = {
            "status": "error",
            "message": "LOCAL_PROJECT_PATH is not configured",
            "summary": {}
        }

    print("==========================================\n")

    # Step 7: Generate final risk report

    final_risk_report = generate_final_report(
    results,
    test_execution
)
    # Step 8: Calculate total execution time

    total_time = time.time() - total_start

    print("------------------------------------")

    print(
        "Total execution time:",
        round(total_time, 2),
        "seconds"
    )

    print("====================================\n")

    # Step 9: Return final response

    return {
        "pull_number": pull_number,
        "total_methods_analyzed": len(results),
        "generated_results": results,
        "test_execution": test_execution,
        "final_risk_report": final_risk_report,
        "execution_time_seconds": round(total_time, 2)
    }