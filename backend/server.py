from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import IndexModel, TEXT
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timedelta
import jwt
import bcrypt
from enum import Enum


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# JWT Configuration
JWT_SECRET = "vtalk_social_network_secret_key_2025"
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24 * 7  # 1 week

# Create the main app without a prefix
app = FastAPI(title="Vtalk Social Network API")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Security
security = HTTPBearer()

# Enums
class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"

class PostType(str, Enum):
    VIDEO = "video"
    AUDIO = "audio"

class CommentType(str, Enum):
    VIDEO = "video"
    AUDIO = "audio"

# Models
class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: EmailStr
    username: str
    password_hash: str
    role: UserRole = UserRole.USER
    country: str
    language: str = "en"
    profile_picture: Optional[str] = None  # base64 encoded
    created_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True

class UserRegister(BaseModel):
    email: EmailStr
    username: str
    password: str
    country: str
    language: str = "en"

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Post(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    username: str
    content_type: PostType
    media_data: str  # base64 encoded video/audio
    text_content: str = ""  # max 3 words
    created_at: datetime = Field(default_factory=datetime.utcnow)
    likes_count: int = 0
    comments_count: int = 0
    is_active: bool = True

class PostCreate(BaseModel):
    content_type: PostType
    media_data: str
    text_content: str = ""

class Comment(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    post_id: str
    user_id: str
    username: str
    content_type: CommentType
    media_data: str  # base64 encoded video/audio
    symbols: str = ""  # only symbols allowed
    created_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True

class CommentCreate(BaseModel):
    content_type: CommentType
    media_data: str
    symbols: str = ""

class UserResponse(BaseModel):
    id: str
    email: EmailStr
    username: str
    role: UserRole = UserRole.USER
    country: str
    language: str = "en"
    profile_picture: Optional[str] = None
    created_at: datetime
    is_active: bool = True

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict

# Utility functions
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))

def create_access_token(user_id: str, email: str, role: str):
    expire = datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS)
    to_encode = {"sub": user_id, "email": email, "role": role, "exp": expire}
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return encoded_jwt

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        
        user = await db.users.find_one({"id": user_id})
        if user is None:
            raise HTTPException(status_code=401, detail="User not found")
        
        # Remove MongoDB fields for User object creation
        user.pop('_id', None)
        return User(**user)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

async def get_admin_user(current_user: User = Depends(get_current_user)):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user

# Authentication Routes
@api_router.post("/auth/register", response_model=TokenResponse)
async def register(user_data: UserRegister):
    # Check if user exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    existing_username = await db.users.find_one({"username": user_data.username})
    if existing_username:
        raise HTTPException(status_code=400, detail="Username already taken")
    
    # Validate text content (max 3 words for posts later)
    if len(user_data.username.split()) > 3:
        raise HTTPException(status_code=400, detail="Username cannot exceed 3 words")
    
    # Create user
    user = User(
        email=user_data.email,
        username=user_data.username,
        password_hash=hash_password(user_data.password),
        country=user_data.country,
        language=user_data.language
    )
    
    await db.users.insert_one(user.dict())
    
    # Create token
    token = create_access_token(user.id, user.email, user.role)
    
    user_dict = user.dict()
    user_dict.pop('password_hash', None)  # Remove password from response
    
    return TokenResponse(
        access_token=token,
        user=user_dict
    )

@api_router.post("/auth/login", response_model=TokenResponse)
async def login(login_data: UserLogin):
    user = await db.users.find_one({"email": login_data.email})
    if not user or not verify_password(login_data.password, user['password_hash']):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if not user.get('is_active', True):
        raise HTTPException(status_code=401, detail="Account is disabled")
    
    token = create_access_token(user['id'], user['email'], user['role'])
    
    # Remove MongoDB fields and password from response
    user.pop('password_hash', None)
    user.pop('_id', None)
    
    return TokenResponse(
        access_token=token,
        user=user
    )

# Posts Routes
@api_router.post("/posts", response_model=Post)
async def create_post(post_data: PostCreate, current_user: User = Depends(get_current_user)):
    # Validate text content (max 3 words)
    if post_data.text_content and len(post_data.text_content.split()) > 3:
        raise HTTPException(status_code=400, detail="Text content cannot exceed 3 words")
    
    post = Post(
        user_id=current_user.id,
        username=current_user.username,
        content_type=post_data.content_type,
        media_data=post_data.media_data,
        text_content=post_data.text_content
    )
    
    await db.posts.insert_one(post.dict())
    return post

@api_router.get("/posts", response_model=List[Post])
async def get_posts(skip: int = 0, limit: int = 20):
    posts = await db.posts.find({"is_active": True}).sort("created_at", -1).skip(skip).limit(limit).to_list(limit)
    return [Post(**post) for post in posts]

@api_router.get("/posts/{post_id}", response_model=Post)
async def get_post(post_id: str):
    post = await db.posts.find_one({"id": post_id, "is_active": True})
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return Post(**post)

# Comments Routes
@api_router.post("/posts/{post_id}/comments", response_model=Comment)
async def create_comment(post_id: str, comment_data: CommentCreate, current_user: User = Depends(get_current_user)):
    # Check if post exists
    post = await db.posts.find_one({"id": post_id, "is_active": True})
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    comment = Comment(
        post_id=post_id,
        user_id=current_user.id,
        username=current_user.username,
        content_type=comment_data.content_type,
        media_data=comment_data.media_data,
        symbols=comment_data.symbols
    )
    
    await db.comments.insert_one(comment.dict())
    
    # Update comment count
    await db.posts.update_one(
        {"id": post_id},
        {"$inc": {"comments_count": 1}}
    )
    
    return comment

@api_router.get("/posts/{post_id}/comments", response_model=List[Comment])
async def get_comments(post_id: str, skip: int = 0, limit: int = 50):
    comments = await db.comments.find({"post_id": post_id, "is_active": True}).sort("created_at", 1).skip(skip).limit(limit).to_list(limit)
    return [Comment(**comment) for comment in comments]

# Admin Routes
@api_router.get("/admin/users", response_model=List[UserResponse])
async def get_users(admin_user: User = Depends(get_admin_user), skip: int = 0, limit: int = 50):
    users = await db.users.find().skip(skip).limit(limit).to_list(limit)
    for user in users:
        user.pop('password_hash', None)
        user.pop('_id', None)
    return [UserResponse(**user) for user in users]

@api_router.delete("/admin/posts/{post_id}")
async def delete_post(post_id: str, admin_user: User = Depends(get_admin_user)):
    result = await db.posts.update_one(
        {"id": post_id},
        {"$set": {"is_active": False}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Post not found")
    return {"message": "Post deleted successfully"}

@api_router.delete("/admin/comments/{comment_id}")
async def delete_comment(comment_id: str, admin_user: User = Depends(get_admin_user)):
    result = await db.comments.update_one(
        {"id": comment_id},
        {"$set": {"is_active": False}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Comment not found")
    return {"message": "Comment deleted successfully"}

# Test endpoint to promote user to admin (for testing only)
@api_router.post("/test/promote-admin/{user_id}")
async def promote_to_admin(user_id: str):
    """Test endpoint to promote a user to admin role - FOR TESTING ONLY"""
    result = await db.users.update_one(
        {"id": user_id},
        {"$set": {"role": "admin"}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "User promoted to admin successfully"}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
