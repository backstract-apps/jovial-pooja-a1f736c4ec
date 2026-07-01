from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_post_comments(
    request: Request,
    db: Session,
):

    query = db.query(models.PostComments)

    post_comments_all = query.all()
    post_comments_all = (
        [new_data.to_dict() for new_data in post_comments_all]
        if post_comments_all
        else post_comments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_comments_all": post_comments_all},
    }
    return res


async def get_post_comments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PostComments)
    query = query.filter(and_(models.PostComments.id == id))

    post_comments_one = query.first()

    post_comments_one = (
        (
            post_comments_one.to_dict()
            if hasattr(post_comments_one, "to_dict")
            else vars(post_comments_one)
        )
        if post_comments_one
        else post_comments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_comments_one": post_comments_one},
    }
    return res


async def post_post_comments(
    request: Request,
    db: Session,
    raw_data: schemas.PostPostComments,
):
    post_id: Union[int, float] = raw_data.post_id
    user_id: Union[int, float] = raw_data.user_id
    content_text: str = raw_data.content_text
    doodle_reply_url: str = raw_data.doodle_reply_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "post_id": post_id,
        "user_id": user_id,
        "content_text": content_text,
        "created_at_dt": created_at_dt,
        "doodle_reply_url": doodle_reply_url,
    }
    new_post_comments = models.PostComments(**record_to_be_added)
    db.add(new_post_comments)
    db.commit()
    db.refresh(new_post_comments)
    post_comments_inserted_record = new_post_comments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_comments_inserted_record": post_comments_inserted_record},
    }
    return res


async def get_doodle_challenges(
    request: Request,
    db: Session,
):

    query = db.query(models.DoodleChallenges)

    doodle_challenges_all = query.all()
    doodle_challenges_all = (
        [new_data.to_dict() for new_data in doodle_challenges_all]
        if doodle_challenges_all
        else doodle_challenges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doodle_challenges_all": doodle_challenges_all},
    }
    return res


async def get_post_likes(
    request: Request,
    db: Session,
):

    query = db.query(models.PostLikes)

    post_likes_all = query.all()
    post_likes_all = (
        [new_data.to_dict() for new_data in post_likes_all]
        if post_likes_all
        else post_likes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_likes_all": post_likes_all},
    }
    return res


async def get_post_likes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PostLikes)
    query = query.filter(and_(models.PostLikes.id == id))

    post_likes_one = query.first()

    post_likes_one = (
        (
            post_likes_one.to_dict()
            if hasattr(post_likes_one, "to_dict")
            else vars(post_likes_one)
        )
        if post_likes_one
        else post_likes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_likes_one": post_likes_one},
    }
    return res


async def post_post_likes(
    request: Request,
    db: Session,
    raw_data: schemas.PostPostLikes,
):
    post_id: Union[int, float] = raw_data.post_id
    user_id: Union[int, float] = raw_data.user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "post_id": post_id,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
    }
    new_post_likes = models.PostLikes(**record_to_be_added)
    db.add(new_post_likes)
    db.commit()
    db.refresh(new_post_likes)
    post_likes_inserted_record = new_post_likes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_likes_inserted_record": post_likes_inserted_record},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def get_user_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.UserNotifications)

    user_notifications_all = query.all()
    user_notifications_all = (
        [new_data.to_dict() for new_data in user_notifications_all]
        if user_notifications_all
        else user_notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_notifications_all": user_notifications_all},
    }
    return res


async def get_user_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserNotifications)
    query = query.filter(and_(models.UserNotifications.id == id))

    user_notifications_one = query.first()

    user_notifications_one = (
        (
            user_notifications_one.to_dict()
            if hasattr(user_notifications_one, "to_dict")
            else vars(user_notifications_one)
        )
        if user_notifications_one
        else user_notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_notifications_one": user_notifications_one},
    }
    return res


async def post_user_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    source_user_id: Union[int, float] = raw_data.source_user_id
    target_type: str = raw_data.target_type
    target_id: Union[int, float] = raw_data.target_id
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_read": is_read,
        "user_id": user_id,
        "target_id": target_id,
        "target_type": target_type,
        "created_at_dt": created_at_dt,
        "source_user_id": source_user_id,
        "notification_type": notification_type,
    }
    new_user_notifications = models.UserNotifications(**record_to_be_added)
    db.add(new_user_notifications)
    db.commit()
    db.refresh(new_user_notifications)
    user_notifications_inserted_record = new_user_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_notifications_inserted_record": user_notifications_inserted_record
        },
    }
    return res


async def put_user_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    source_user_id: Union[int, float] = raw_data.source_user_id
    target_type: str = raw_data.target_type
    target_id: Union[int, float] = raw_data.target_id
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserNotifications)
    query = query.filter(and_(models.UserNotifications.id == id))
    user_notifications_edited_record = query.first()

    if user_notifications_edited_record:
        for key, value in {
            "id": id,
            "is_read": is_read,
            "user_id": user_id,
            "target_id": target_id,
            "target_type": target_type,
            "created_at_dt": created_at_dt,
            "source_user_id": source_user_id,
            "notification_type": notification_type,
        }.items():
            setattr(user_notifications_edited_record, key, value)

        db.commit()

        db.refresh(user_notifications_edited_record)

        user_notifications_edited_record = (
            user_notifications_edited_record.to_dict()
            if hasattr(user_notifications_edited_record, "to_dict")
            else vars(user_notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_notifications_edited_record": user_notifications_edited_record},
    }
    return res


async def get_doodle_collections(
    request: Request,
    db: Session,
):

    query = db.query(models.DoodleCollections)

    doodle_collections_all = query.all()
    doodle_collections_all = (
        [new_data.to_dict() for new_data in doodle_collections_all]
        if doodle_collections_all
        else doodle_collections_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doodle_collections_all": doodle_collections_all},
    }
    return res


async def get_doodle_collections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DoodleCollections)
    query = query.filter(and_(models.DoodleCollections.id == id))

    doodle_collections_one = query.first()

    doodle_collections_one = (
        (
            doodle_collections_one.to_dict()
            if hasattr(doodle_collections_one, "to_dict")
            else vars(doodle_collections_one)
        )
        if doodle_collections_one
        else doodle_collections_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doodle_collections_one": doodle_collections_one},
    }
    return res


async def post_doodle_collections(
    request: Request,
    db: Session,
    raw_data: schemas.PostDoodleCollections,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    cover_image_url: str = raw_data.cover_image_url
    is_public: Union[int, float] = raw_data.is_public
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "user_id": user_id,
        "is_public": is_public,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "cover_image_url": cover_image_url,
    }
    new_doodle_collections = models.DoodleCollections(**record_to_be_added)
    db.add(new_doodle_collections)
    db.commit()
    db.refresh(new_doodle_collections)
    doodle_collections_inserted_record = new_doodle_collections.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "doodle_collections_inserted_record": doodle_collections_inserted_record
        },
    }
    return res


async def get_doodle_posts(
    request: Request,
    db: Session,
):

    query = db.query(models.DoodlePosts)

    doodle_posts_all = query.all()
    doodle_posts_all = (
        [new_data.to_dict() for new_data in doodle_posts_all]
        if doodle_posts_all
        else doodle_posts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doodle_posts_all": doodle_posts_all},
    }
    return res


async def get_user_follows(
    request: Request,
    db: Session,
):

    query = db.query(models.UserFollows)

    user_follows_all = query.all()
    user_follows_all = (
        [new_data.to_dict() for new_data in user_follows_all]
        if user_follows_all
        else user_follows_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_follows_all": user_follows_all},
    }
    return res


async def get_collection_items(
    request: Request,
    db: Session,
):

    query = db.query(models.CollectionItems)

    collection_items_all = query.all()
    collection_items_all = (
        [new_data.to_dict() for new_data in collection_items_all]
        if collection_items_all
        else collection_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collection_items_all": collection_items_all},
    }
    return res


async def get_collection_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CollectionItems)
    query = query.filter(and_(models.CollectionItems.id == id))

    collection_items_one = query.first()

    collection_items_one = (
        (
            collection_items_one.to_dict()
            if hasattr(collection_items_one, "to_dict")
            else vars(collection_items_one)
        )
        if collection_items_one
        else collection_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collection_items_one": collection_items_one},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_user_follows_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserFollows)
    query = query.filter(and_(models.UserFollows.id == id))

    user_follows_one = query.first()

    user_follows_one = (
        (
            user_follows_one.to_dict()
            if hasattr(user_follows_one, "to_dict")
            else vars(user_follows_one)
        )
        if user_follows_one
        else user_follows_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_follows_one": user_follows_one},
    }
    return res


async def post_user_follows(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserFollows,
):
    follower_id: Union[int, float] = raw_data.follower_id
    following_id: Union[int, float] = raw_data.following_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "follower_id": follower_id,
        "following_id": following_id,
        "created_at_dt": created_at_dt,
    }
    new_user_follows = models.UserFollows(**record_to_be_added)
    db.add(new_user_follows)
    db.commit()
    db.refresh(new_user_follows)
    user_follows_inserted_record = new_user_follows.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_follows_inserted_record": user_follows_inserted_record},
    }
    return res


async def put_user_follows_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserFollowsId,
):
    id: str = raw_data.id
    follower_id: Union[int, float] = raw_data.follower_id
    following_id: Union[int, float] = raw_data.following_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserFollows)
    query = query.filter(and_(models.UserFollows.id == id))
    user_follows_edited_record = query.first()

    if user_follows_edited_record:
        for key, value in {
            "id": id,
            "follower_id": follower_id,
            "following_id": following_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(user_follows_edited_record, key, value)

        db.commit()

        db.refresh(user_follows_edited_record)

        user_follows_edited_record = (
            user_follows_edited_record.to_dict()
            if hasattr(user_follows_edited_record, "to_dict")
            else vars(user_follows_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_follows_edited_record": user_follows_edited_record},
    }
    return res


async def get_doodle_posts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DoodlePosts)
    query = query.filter(and_(models.DoodlePosts.id == id))

    doodle_posts_one = query.first()

    doodle_posts_one = (
        (
            doodle_posts_one.to_dict()
            if hasattr(doodle_posts_one, "to_dict")
            else vars(doodle_posts_one)
        )
        if doodle_posts_one
        else doodle_posts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doodle_posts_one": doodle_posts_one},
    }
    return res


async def post_doodle_posts(
    request: Request,
    db: Session,
    raw_data: schemas.PostDoodlePosts,
):
    user_id: Union[int, float] = raw_data.user_id
    canvas_image_url: str = raw_data.canvas_image_url
    caption: str = raw_data.caption
    tags: str = raw_data.tags
    like_count: Union[int, float] = raw_data.like_count
    comment_count: Union[int, float] = raw_data.comment_count
    is_challenge_entry: Union[int, float] = raw_data.is_challenge_entry
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "tags": tags,
        "caption": caption,
        "user_id": user_id,
        "like_count": like_count,
        "comment_count": comment_count,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "canvas_image_url": canvas_image_url,
        "is_challenge_entry": is_challenge_entry,
    }
    new_doodle_posts = models.DoodlePosts(**record_to_be_added)
    db.add(new_doodle_posts)
    db.commit()
    db.refresh(new_doodle_posts)
    doodle_posts_inserted_record = new_doodle_posts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doodle_posts_inserted_record": doodle_posts_inserted_record},
    }
    return res


async def put_doodle_posts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDoodlePostsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    canvas_image_url: str = raw_data.canvas_image_url
    caption: str = raw_data.caption
    tags: str = raw_data.tags
    like_count: Union[int, float] = raw_data.like_count
    comment_count: Union[int, float] = raw_data.comment_count
    is_challenge_entry: Union[int, float] = raw_data.is_challenge_entry
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.DoodlePosts)
    query = query.filter(and_(models.DoodlePosts.id == id))
    doodle_posts_edited_record = query.first()

    if doodle_posts_edited_record:
        for key, value in {
            "id": id,
            "tags": tags,
            "caption": caption,
            "user_id": user_id,
            "like_count": like_count,
            "comment_count": comment_count,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "canvas_image_url": canvas_image_url,
            "is_challenge_entry": is_challenge_entry,
        }.items():
            setattr(doodle_posts_edited_record, key, value)

        db.commit()

        db.refresh(doodle_posts_edited_record)

        doodle_posts_edited_record = (
            doodle_posts_edited_record.to_dict()
            if hasattr(doodle_posts_edited_record, "to_dict")
            else vars(doodle_posts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doodle_posts_edited_record": doodle_posts_edited_record},
    }
    return res


async def get_doodle_challenges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DoodleChallenges)
    query = query.filter(and_(models.DoodleChallenges.id == id))

    doodle_challenges_one = query.first()

    doodle_challenges_one = (
        (
            doodle_challenges_one.to_dict()
            if hasattr(doodle_challenges_one, "to_dict")
            else vars(doodle_challenges_one)
        )
        if doodle_challenges_one
        else doodle_challenges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doodle_challenges_one": doodle_challenges_one},
    }
    return res


async def post_doodle_challenges(
    request: Request,
    db: Session,
    raw_data: schemas.PostDoodleChallenges,
):
    title: str = raw_data.title
    description: str = raw_data.description
    prompt: str = raw_data.prompt
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "prompt": prompt,
        "description": description,
        "end_date_dt": end_date_dt,
        "created_at_dt": created_at_dt,
        "start_date_dt": start_date_dt,
    }
    new_doodle_challenges = models.DoodleChallenges(**record_to_be_added)
    db.add(new_doodle_challenges)
    db.commit()
    db.refresh(new_doodle_challenges)
    doodle_challenges_inserted_record = new_doodle_challenges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "doodle_challenges_inserted_record": doodle_challenges_inserted_record
        },
    }
    return res


async def put_doodle_challenges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDoodleChallengesId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    description: str = raw_data.description
    prompt: str = raw_data.prompt
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DoodleChallenges)
    query = query.filter(and_(models.DoodleChallenges.id == id))
    doodle_challenges_edited_record = query.first()

    if doodle_challenges_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "prompt": prompt,
            "description": description,
            "end_date_dt": end_date_dt,
            "created_at_dt": created_at_dt,
            "start_date_dt": start_date_dt,
        }.items():
            setattr(doodle_challenges_edited_record, key, value)

        db.commit()

        db.refresh(doodle_challenges_edited_record)

        doodle_challenges_edited_record = (
            doodle_challenges_edited_record.to_dict()
            if hasattr(doodle_challenges_edited_record, "to_dict")
            else vars(doodle_challenges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doodle_challenges_edited_record": doodle_challenges_edited_record},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    display_name: str = raw_data.display_name
    bio: str = raw_data.bio
    avatar_url: str = raw_data.avatar_url
    follower_count: Union[int, float] = raw_data.follower_count
    following_count: Union[int, float] = raw_data.following_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "bio": bio,
        "user_id": user_id,
        "username": username,
        "avatar_url": avatar_url,
        "display_name": display_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "follower_count": follower_count,
        "following_count": following_count,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    display_name: str = raw_data.display_name
    bio: str = raw_data.bio
    avatar_url: str = raw_data.avatar_url
    follower_count: Union[int, float] = raw_data.follower_count
    following_count: Union[int, float] = raw_data.following_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "user_id": user_id,
            "username": username,
            "avatar_url": avatar_url,
            "display_name": display_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "follower_count": follower_count,
            "following_count": following_count,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def post_collection_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostCollectionItems,
):
    collection_id: Union[int, float] = raw_data.collection_id
    post_id: Union[int, float] = raw_data.post_id
    added_at_dt: str = convert_to_datetime(raw_data.added_at_dt)

    record_to_be_added = {
        "post_id": post_id,
        "added_at_dt": added_at_dt,
        "collection_id": collection_id,
    }
    new_collection_items = models.CollectionItems(**record_to_be_added)
    db.add(new_collection_items)
    db.commit()
    db.refresh(new_collection_items)
    collection_items_inserted_record = new_collection_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collection_items_inserted_record": collection_items_inserted_record},
    }
    return res


async def put_collection_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCollectionItemsId,
):
    id: str = raw_data.id
    collection_id: Union[int, float] = raw_data.collection_id
    post_id: Union[int, float] = raw_data.post_id
    added_at_dt: str = convert_to_datetime(raw_data.added_at_dt)

    query = db.query(models.CollectionItems)
    query = query.filter(and_(models.CollectionItems.id == id))
    collection_items_edited_record = query.first()

    if collection_items_edited_record:
        for key, value in {
            "id": id,
            "post_id": post_id,
            "added_at_dt": added_at_dt,
            "collection_id": collection_id,
        }.items():
            setattr(collection_items_edited_record, key, value)

        db.commit()

        db.refresh(collection_items_edited_record)

        collection_items_edited_record = (
            collection_items_edited_record.to_dict()
            if hasattr(collection_items_edited_record, "to_dict")
            else vars(collection_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collection_items_edited_record": collection_items_edited_record},
    }
    return res


async def delete_collection_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CollectionItems)
    query = query.filter(and_(models.CollectionItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        collection_items_deleted = record_to_delete.to_dict()
    else:
        collection_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collection_items_deleted": collection_items_deleted},
    }
    return res


async def put_doodle_collections_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDoodleCollectionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    cover_image_url: str = raw_data.cover_image_url
    is_public: Union[int, float] = raw_data.is_public
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.DoodleCollections)
    query = query.filter(and_(models.DoodleCollections.id == id))
    doodle_collections_edited_record = query.first()

    if doodle_collections_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "user_id": user_id,
            "is_public": is_public,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "cover_image_url": cover_image_url,
        }.items():
            setattr(doodle_collections_edited_record, key, value)

        db.commit()

        db.refresh(doodle_collections_edited_record)

        doodle_collections_edited_record = (
            doodle_collections_edited_record.to_dict()
            if hasattr(doodle_collections_edited_record, "to_dict")
            else vars(doodle_collections_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doodle_collections_edited_record": doodle_collections_edited_record},
    }
    return res


async def delete_doodle_collections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DoodleCollections)
    query = query.filter(and_(models.DoodleCollections.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        doodle_collections_deleted = record_to_delete.to_dict()
    else:
        doodle_collections_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doodle_collections_deleted": doodle_collections_deleted},
    }
    return res


async def put_post_likes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPostLikesId,
):
    id: str = raw_data.id
    post_id: Union[int, float] = raw_data.post_id
    user_id: Union[int, float] = raw_data.user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PostLikes)
    query = query.filter(and_(models.PostLikes.id == id))
    post_likes_edited_record = query.first()

    if post_likes_edited_record:
        for key, value in {
            "id": id,
            "post_id": post_id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(post_likes_edited_record, key, value)

        db.commit()

        db.refresh(post_likes_edited_record)

        post_likes_edited_record = (
            post_likes_edited_record.to_dict()
            if hasattr(post_likes_edited_record, "to_dict")
            else vars(post_likes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_likes_edited_record": post_likes_edited_record},
    }
    return res


async def put_post_comments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPostCommentsId,
):
    id: str = raw_data.id
    post_id: Union[int, float] = raw_data.post_id
    user_id: Union[int, float] = raw_data.user_id
    content_text: str = raw_data.content_text
    doodle_reply_url: str = raw_data.doodle_reply_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PostComments)
    query = query.filter(and_(models.PostComments.id == id))
    post_comments_edited_record = query.first()

    if post_comments_edited_record:
        for key, value in {
            "id": id,
            "post_id": post_id,
            "user_id": user_id,
            "content_text": content_text,
            "created_at_dt": created_at_dt,
            "doodle_reply_url": doodle_reply_url,
        }.items():
            setattr(post_comments_edited_record, key, value)

        db.commit()

        db.refresh(post_comments_edited_record)

        post_comments_edited_record = (
            post_comments_edited_record.to_dict()
            if hasattr(post_comments_edited_record, "to_dict")
            else vars(post_comments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_comments_edited_record": post_comments_edited_record},
    }
    return res


async def delete_post_comments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PostComments)
    query = query.filter(and_(models.PostComments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        post_comments_deleted = record_to_delete.to_dict()
    else:
        post_comments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_comments_deleted": post_comments_deleted},
    }
    return res


async def delete_user_follows_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserFollows)
    query = query.filter(and_(models.UserFollows.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_follows_deleted = record_to_delete.to_dict()
    else:
        user_follows_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_follows_deleted": user_follows_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """hfuHqRQcEXXdfoj1vi5SSu_EZ04k6DGmzdjI8UgYHYo="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def delete_post_likes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PostLikes)
    query = query.filter(and_(models.PostLikes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        post_likes_deleted = record_to_delete.to_dict()
    else:
        post_likes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"post_likes_deleted": post_likes_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJrZXNoYXYuc2hhcm1hQG5vdm9zdGFjay5jb20iLCAidXNlcl9pZCI6ICI0NGFjNTA2NmRiODE0ZWZjYmI2ZDJlZDY1ZDRiYjk2OCIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICI0NGFjNTA2NmRiODE0ZWZjYmI2ZDJlZDY1ZDRiYjk2OCIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MzQ4NDQwNSwgImV4cGlyeV90aW1lIjogMTc4MzQ4NDQwNX0jMGFh-VudzAw-20BXd6qZ7RWbNvhRZB5y6IuL0fTADjWw53qgSA1CFCouzqQM2rt9dKS1X2ye0OTF4bFG0F8O",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_46a1c4ab348a47e886dc1b83019a4966",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def delete_doodle_challenges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DoodleChallenges)
    query = query.filter(and_(models.DoodleChallenges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        doodle_challenges_deleted = record_to_delete.to_dict()
    else:
        doodle_challenges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doodle_challenges_deleted": doodle_challenges_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """hfuHqRQcEXXdfoj1vi5SSu_EZ04k6DGmzdjI8UgYHYo="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def delete_doodle_posts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DoodlePosts)
    query = query.filter(and_(models.DoodlePosts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        doodle_posts_deleted = record_to_delete.to_dict()
    else:
        doodle_posts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doodle_posts_deleted": doodle_posts_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """hfuHqRQcEXXdfoj1vi5SSu_EZ04k6DGmzdjI8UgYHYo=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def delete_user_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserNotifications)
    query = query.filter(and_(models.UserNotifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_notifications_deleted = record_to_delete.to_dict()
    else:
        user_notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_notifications_deleted": user_notifications_deleted},
    }
    return res
