from fastapi import status


class AppError(Exception):
    def __init__(self, detail: str, status_code: int):
        self.detail = detail
        self.status_code = status_code


class NotFoundError(AppError):
    def __init__(self, detail: str):
        super().__init__(detail, status.HTTP_404_NOT_FOUND)


class DuplicateError(AppError):
    def __init__(self, detail: str):
        super().__init__(detail, status.HTTP_400_BAD_REQUEST)


class InvalidStateTransitionError(AppError):
    def __init__(self, detail: str):
        super().__init__(detail, status.HTTP_409_CONFLICT)
