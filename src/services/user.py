from src.models.user import User
from src.repositories.user import UserRepository
from src.schemas.user import UserCreate, UserUpdate
from src.exceptions import NotFoundError, DuplicateError


class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    def create_user(self, data: UserCreate) -> User:
        if self.repo.get_by_email(data.email):
            raise DuplicateError("이미 존재하는 이메일입니다.")
        return self.repo.create(data.email)

    def get_user(self, user_id: int) -> User:
        user = self.repo.get_by_id(user_id)
        if not user:
            raise NotFoundError("사용자를 찾을 수 없습니다.")
        return user

    def list_users(self) -> list[User]:
        return self.repo.get_all()

    def update_user(self, user_id: int, data: UserUpdate) -> User:
        user = self.repo.get_by_id(user_id)
        if not user:
            raise NotFoundError("사용자를 찾을 수 없습니다.")
        if data.email:
            existing = self.repo.get_by_email(data.email)
            if existing and existing.id != user_id:
                raise DuplicateError("이미 존재하는 이메일입니다.")
            return self.repo.update_email(user, data.email)
        return user

    def delete_user(self, user_id: int) -> None:
        user = self.repo.get_by_id(user_id)
        if not user:
            raise NotFoundError("사용자를 찾을 수 없습니다.")
        self.repo.delete(user)
