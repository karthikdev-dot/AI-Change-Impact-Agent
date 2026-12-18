from fastapi import APIRouter, HTTPException

from App.Services import github_service

router = APIRouter()


@router.get("/github/repository")
def repository():
    try:
        return github_service.get_repository()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/github/pulls")
def pull_requests():
    try:
        return github_service.get_pull_requests()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/github/pulls/{pull_number}/files")
def pull_request_files(pull_number: int):
    try:
        return github_service.get_pull_request_files(pull_number)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/github/pulls/{pull_number}/analyze")
def analyze_pull_request(pull_number: int):
    try:
        return github_service.analyze_pull_request(pull_number)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/github/pulls/{pull_number}/dependencies")
def analyze_dependencies_endpoint(pull_number: int):
    try:
        return github_service.analyze_pull_request_dependencies(
            pull_number
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/github/pulls/{pull_number}/test-cases")
def generate_test_cases_endpoint(pull_number: int):
    try:
        return github_service.generate_pull_request_test_cases(
            pull_number
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/github/pulls/{pull_number}/test-analysis")
def pull_request_test_analysis(pull_number: int):
    return github_service.generate_pull_request_test_cases(pull_number)