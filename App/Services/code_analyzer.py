
import re


def extract_java_methods(code: str):
    """
    Extract Java method names and signatures from source code.
    """

    methods = []

    pattern = r"""
        (?:public|private|protected)
        \s+
        (?:static\s+)?
        [\w<>\[\], ?]+
        \s+
        (\w+)
        \s*
        \([^)]*\)
        \s*
        (?:throws\s+[\w,\s]+)?
        \{
    """

    matches = re.finditer(pattern, code, re.VERBOSE)

    for match in matches:

        method_name = match.group(1)

        method_signature = (
            match.group(0)
            .strip()
            .rstrip("{")
            .strip()
        )

        methods.append({
            "method_name": method_name,
            "method_signature": method_signature
        })

    return methods


def analyze_java_patch(patch: str):
    """
    Identify Java methods from GitHub PR patch context.
    """

    if not patch:
        return {
            "changed_methods": [],
            "message": "No patch available"
        }

    changed_methods = []

    pattern = r"""
        (?:public|private|protected)
        \s+
        (?:static\s+)?
        [\w<>\[\], ?]+
        \s+
        (\w+)
        \s*
        \(
    """

    matches = re.finditer(pattern, patch, re.VERBOSE)

    for match in matches:

        method_name = match.group(1)

        if method_name not in changed_methods:
            changed_methods.append(method_name)

    return {
        "changed_methods": changed_methods,
        "message": (
            "Java patch analyzed successfully"
            if changed_methods
            else "No method declaration found in patch context"
        )
    }


def analyze_changed_file(filename: str, patch: str):
    """
    Analyze a changed file from a GitHub Pull Request.
    """

    if not filename.endswith(".java"):

        return {
            "filename": filename,
            "language": "Unknown",
            "changed_methods": [],
            "message": "Not a Java file"
        }

    result = analyze_java_patch(patch)

    return {
        "filename": filename,
        "language": "Java",
        "changed_methods": result["changed_methods"],
        "message": result["message"]
    }


def extract_method_code(code: str, method_name: str):
    """
    Extract the complete Java method implementation.
    """

    pattern = (
        r'\b(?:public|private|protected)\s+'
        r'(?:static\s+)?[\w<>\[\], ?]+\s+'
        + re.escape(method_name)
        + r'\s*\([^)]*\)\s*(?:throws\s+[\w,\s]+)?\s*\{'
    )

    match = re.search(pattern, code)

    if not match:
        return None

    start = match.start()
    opening_brace = code.find("{", match.start())

    brace_count = 0

    for i in range(opening_brace, len(code)):

        if code[i] == "{":
            brace_count += 1

        elif code[i] == "}":
            brace_count -= 1

            if brace_count == 0:
                return code[start:i + 1]

    return None