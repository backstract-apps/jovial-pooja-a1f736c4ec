from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class CollectionItems(BaseModel):
    collection_id: int
    post_id: int
    added_at_dt: Optional[Any]=None


class ReadCollectionItems(BaseModel):
    collection_id: int
    post_id: int
    added_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DoodleChallenges(BaseModel):
    title: str
    description: Optional[str]=None
    prompt: Optional[str]=None
    start_date_dt: Optional[Any]=None
    end_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadDoodleChallenges(BaseModel):
    title: str
    description: Optional[str]=None
    prompt: Optional[str]=None
    start_date_dt: Optional[Any]=None
    end_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DoodleCollections(BaseModel):
    user_id: int
    title: str
    cover_image_url: Optional[str]=None
    is_public: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadDoodleCollections(BaseModel):
    user_id: int
    title: str
    cover_image_url: Optional[str]=None
    is_public: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DoodlePosts(BaseModel):
    user_id: int
    canvas_image_url: str
    caption: Optional[str]=None
    tags: Optional[str]=None
    like_count: Optional[Union[int, float]]=None
    comment_count: Optional[Union[int, float]]=None
    is_challenge_entry: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadDoodlePosts(BaseModel):
    user_id: int
    canvas_image_url: str
    caption: Optional[str]=None
    tags: Optional[str]=None
    like_count: Optional[Union[int, float]]=None
    comment_count: Optional[Union[int, float]]=None
    is_challenge_entry: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PostComments(BaseModel):
    post_id: int
    user_id: int
    content_text: Optional[str]=None
    doodle_reply_url: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadPostComments(BaseModel):
    post_id: int
    user_id: int
    content_text: Optional[str]=None
    doodle_reply_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PostLikes(BaseModel):
    post_id: int
    user_id: int
    created_at_dt: Optional[Any]=None


class ReadPostLikes(BaseModel):
    post_id: int
    user_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserFollows(BaseModel):
    follower_id: int
    following_id: int
    created_at_dt: Optional[Any]=None


class ReadUserFollows(BaseModel):
    follower_id: int
    following_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserNotifications(BaseModel):
    user_id: int
    notification_type: Optional[str]=None
    source_user_id: Optional[Union[int, float]]=None
    target_type: Optional[str]=None
    target_id: Optional[Union[int, float]]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadUserNotifications(BaseModel):
    user_id: int
    notification_type: Optional[str]=None
    source_user_id: Optional[Union[int, float]]=None
    target_type: Optional[str]=None
    target_id: Optional[Union[int, float]]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    username: Optional[str]=None
    display_name: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    follower_count: Optional[Union[int, float]]=None
    following_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    username: Optional[str]=None
    display_name: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    follower_count: Optional[Union[int, float]]=None
    following_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPostComments(BaseModel):
    post_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    content_text: Optional[str]=None
    doodle_reply_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPostLikes(BaseModel):
    post_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserNotifications(BaseModel):
    user_id: Union[int, float] = Field(...)
    notification_type: Optional[str]=None
    source_user_id: Optional[Union[int, float]]=None
    target_type: Optional[str]=None
    target_id: Optional[Union[int, float]]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    notification_type: Optional[str]=None
    source_user_id: Optional[Union[int, float]]=None
    target_type: Optional[str]=None
    target_id: Optional[Union[int, float]]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDoodleCollections(BaseModel):
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=100)
    cover_image_url: Optional[str]=None
    is_public: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserFollows(BaseModel):
    follower_id: Union[int, float] = Field(...)
    following_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserFollowsId(BaseModel):
    id: str = Field(..., max_length=100)
    follower_id: Union[int, float] = Field(...)
    following_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDoodlePosts(BaseModel):
    user_id: Union[int, float] = Field(...)
    canvas_image_url: str = Field(..., max_length=2048)
    caption: Optional[str]=None
    tags: Optional[str]=None
    like_count: Optional[Union[int, float]]=None
    comment_count: Optional[Union[int, float]]=None
    is_challenge_entry: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDoodlePostsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    canvas_image_url: str = Field(..., max_length=2048)
    caption: Optional[str]=None
    tags: Optional[str]=None
    like_count: Optional[Union[int, float]]=None
    comment_count: Optional[Union[int, float]]=None
    is_challenge_entry: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDoodleChallenges(BaseModel):
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    prompt: Optional[str]=None
    start_date_dt: Optional[str]=None
    end_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDoodleChallengesId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    prompt: Optional[str]=None
    start_date_dt: Optional[str]=None
    end_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    username: Optional[str]=None
    display_name: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    follower_count: Optional[Union[int, float]]=None
    following_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    username: Optional[str]=None
    display_name: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    follower_count: Optional[Union[int, float]]=None
    following_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCollectionItems(BaseModel):
    collection_id: Union[int, float] = Field(...)
    post_id: Union[int, float] = Field(...)
    added_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCollectionItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    collection_id: Union[int, float] = Field(...)
    post_id: Union[int, float] = Field(...)
    added_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDoodleCollectionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=100)
    cover_image_url: Optional[str]=None
    is_public: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPostLikesId(BaseModel):
    id: str = Field(..., max_length=100)
    post_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPostCommentsId(BaseModel):
    id: str = Field(..., max_length=100)
    post_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    content_text: Optional[str]=None
    doodle_reply_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetPostCommentsIdQueryParams(BaseModel):
    """Query parameter validation for get_post_comments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPostLikesIdQueryParams(BaseModel):
    """Query parameter validation for get_post_likes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDoodleCollectionsIdQueryParams(BaseModel):
    """Query parameter validation for get_doodle_collections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCollectionItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_collection_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserFollowsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_follows_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDoodlePostsIdQueryParams(BaseModel):
    """Query parameter validation for get_doodle_posts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDoodleChallengesIdQueryParams(BaseModel):
    """Query parameter validation for get_doodle_challenges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCollectionItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_collection_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDoodleCollectionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_doodle_collections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePostCommentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_post_comments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserFollowsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_follows_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePostLikesIdQueryParams(BaseModel):
    """Query parameter validation for delete_post_likes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDoodleChallengesIdQueryParams(BaseModel):
    """Query parameter validation for delete_doodle_challenges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDoodlePostsIdQueryParams(BaseModel):
    """Query parameter validation for delete_doodle_posts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
