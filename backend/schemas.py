from pydantic import BaseModel

# --------------------------------------------------------------------
# 🧾 USER CREATION SCHEMA
# --------------------------------------------------------------------
class UserCreate(BaseModel):
    """
    Defines the expected input data when creating a new user.
    """
    username: str
    password: str


# --------------------------------------------------------------------
# 👤 USER RESPONSE SCHEMA
# --------------------------------------------------------------------
class User(BaseModel):
    """
    Defines the structure of user data returned by the API.
    Password is intentionally excluded for security reasons.
    """
    id: int
    username: str

    class Config:
        orm_mode = True  # Enables compatibility with SQLAlchemy ORM models
