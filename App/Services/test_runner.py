
import subprocess
import os
import glob
import xml.etree.ElementTree as ET


MAVEN_PATH = r"C:\Maven\apache-maven-3.10.0\bin\mvn.cmd"


def parse_maven_results(project_path):
    """
    Parse Maven Surefire XML reports.
    """

    report_directory = os.path.join(
        project_path,
        "target",
        "surefire-reports"
    )

    report_files = glob.glob(
        os.path.join(report_directory, "TEST-*.xml")
    )

    if not report_files:
        return {
            "report_status": "not_found",
            "message": "No Maven Surefire XML reports found",
            "total_tests": 0,
            "passed": 0,
            "failed": 0,
            "errors": 0,
            "skipped": 0,
            "failed_tests": []
        }

    total_tests = 0
    passed = 0
    failed = 0
    errors = 0
    skipped = 0

    failed_tests = []

    for report_file in report_files:

        try:

            tree = ET.parse(report_file)
            root = tree.getroot()

            for testcase in root.iter("testcase"):

                total_tests += 1

                test_name = testcase.get("name", "Unknown")
                class_name = testcase.get("classname", "Unknown")

                failure = testcase.find("failure")
                error = testcase.find("error")
                skipped_test = testcase.find("skipped")

                if failure is not None:

                    failed += 1

                    failed_tests.append({
                        "test_name": test_name,
                        "class_name": class_name,
                        "failure_type": "Failure",
                        "message": failure.get(
                            "message",
                            failure.text or "Test assertion failed"
                        )
                    })

                elif error is not None:

                    errors += 1

                    failed_tests.append({
                        "test_name": test_name,
                        "class_name": class_name,
                        "failure_type": "Error",
                        "message": error.get(
                            "message",
                            error.text or "Test execution error"
                        )
                    })

                elif skipped_test is not None:

                    skipped += 1

                else:

                    passed += 1

        except ET.ParseError:
            continue

    return {
        "report_status": "available",
        "total_tests": total_tests,
        "passed": passed,
        "failed": failed,
        "errors": errors,
        "skipped": skipped,
        "failed_tests": failed_tests
    }


def run_java_tests(project_path):
    """
    Execute Java tests using Maven and parse the results.
    """

    pom_path = os.path.join(project_path, "pom.xml")

    if not os.path.exists(pom_path):

        return {
            "status": "error",
            "message": "Maven pom.xml not found"
        }

    if not os.path.exists(MAVEN_PATH):

        return {
            "status": "error",
            "message": "Maven executable not found"
        }

    try:

        result = subprocess.run(
            ["cmd", "/c", MAVEN_PATH, "test"],
            cwd=project_path,
            capture_output=True,
            text=True,
            timeout=300
        )

        test_results = parse_maven_results(project_path)

        status = (
            "passed"
            if result.returncode == 0
            else "failed"
        )

        return {

            "status": status,

            "return_code": result.returncode,

            "summary": test_results,

            "output": result.stdout,

            "error": result.stderr

        }

    except subprocess.TimeoutExpired:

        return {
            "status": "timeout",
            "message": "Test execution exceeded 300 seconds"
        }

    except FileNotFoundError:

        return {
            "status": "error",
            "message": "Unable to execute Maven"
        }
