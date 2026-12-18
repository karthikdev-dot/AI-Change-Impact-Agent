
import re
import os


def find_method_dependencies(target_method, java_files):
    """
    Find Java files that call a particular method.

    target_method: Name of the modified method.
    java_files: List of Java file dictionaries containing
                filename and source code.
    """

    dependencies = []

    # Match method calls such as:
    # itemService.GetData()
    # GetData()

    pattern = (
        r'\b'
        + re.escape(target_method)
        + r'\s*\('
    )

    for file in java_files:

        filename = file.get("filename", "")
        code = file.get("content", "")

        if not filename.endswith(".java"):
            continue

        matches = re.findall(pattern, code)

        if matches:

            dependencies.append({
                "filename": filename,
                "method_called": target_method,
                "occurrences": len(matches)
            })

    return dependencies


def analyze_dependencies(target_method, java_files):
    """
    Generate dependency analysis for a changed method.
    """

    dependencies = find_method_dependencies(
        target_method,
        java_files
    )

    return {
        "target_method": target_method,
        "total_dependencies": len(dependencies),
        "dependencies": dependencies,
        "message": (
            "Dependency analysis completed successfully"
            if dependencies
            else "No dependencies found"
        )
    }