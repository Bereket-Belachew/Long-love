import bcrypt
import jwt
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import uuid
from passlib.context import CryptContext

from app.config import settings
from app.models.user import User, UserCreate, UserLogin


class AuthService:
    def __init__(self):
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        self.users: Dict[str, User] = {}  # In-memory storage, keyed by email
        self.user_tokens: Dict[str, str] = {}  # Token to user_id mapping
    
    def hash_password(self, password: str) -> str:
        """Hash a password using bcrypt"""
        return self.pwd_context.hash(password)
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash"""
        return self.pwd_context.verify(plain_password, hashed_password)
    
    def create_access_token(self, data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
        """Create a JWT access token"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=settings.jwt_access_token_expire_minutes)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[str]:
        """Verify a JWT token and return the user_id"""
        try:
            payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
            user_id: str = payload.get("sub")
            if user_id is None:
                return None
            return user_id
        except jwt.PyJWTError:
            return None
    
    def create_user(self, user_create: UserCreate) -> User:
        """Create a new user account"""
        email = user_create.email.lower()
        
        # Check if user already exists
        if email in self.users:
            raise ValueError("User with this email already exists")
        
        # Create user
        user_id = str(uuid.uuid4())
        hashed_password = self.hash_password(user_create.password)
        
        user = User(
            id=user_id,
            email=email,
            name=user_create.name,
            profile_picture_url=user_create.profile_picture_url,
            timezone=user_create.timezone,
            relationship_status=user_create.relationship_status,
            created_at=datetime.utcnow(),
            last_login=datetime.utcnow()
        )
        
        # Store user (in real app, this would be in database)
        self.users[email] = user
        
        # Store password hash separately (in real app, this would be in database)
        self.user_passwords = getattr(self, 'user_passwords', {})
        self.user_passwords[user_id] = hashed_password
        
        return user
    
    def authenticate_user(self, user_login: UserLogin) -> Optional[User]:
        """Authenticate a user with email and password"""
        email = user_login.email.lower()
        
        if email not in self.users:
            return None
        
        user = self.users[email]
        user_passwords = getattr(self, 'user_passwords', {})
        
        if user.id not in user_passwords:
            return None
        
        if not self.verify_password(user_login.password, user_passwords[user.id]):
            return None
        
        # Update last login
        user.last_login = datetime.utcnow()
        self.users[email] = user
        
        return user
    
    def get_user_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID"""
        for user in self.users.values():
            if user.id == user_id:
                return user
        return None
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        return self.users.get(email.lower())
    
    def get_current_user(self, token: str) -> Optional[User]:
        """Get current user from JWT token"""
        user_id = self.verify_token(token)
        if not user_id:
            return None
        return self.get_user_by_id(user_id)
    
    def is_email_taken(self, email: str) -> bool:
        """Check if email is already registered"""
        return email.lower() in self.users


# Global instance
auth_service = AuthService()
