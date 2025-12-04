import json
import hashlib
from pathlib import Path
from datetime import datetime

STORAGE_FILE_PATH = Path(__file__).with_name("account_storage.json")


def load_storage():
    if not STORAGE_FILE_PATH.exists():
        return {
            "next_group_id": 1,
            "next_user_id": 1,
            "next_payload_id": 1,
            "groups": [],
            "users": [],
            "payloads": [],
        }
    with open(STORAGE_FILE_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def save_storage(storage_data):
    with open(STORAGE_FILE_PATH, "w", encoding="utf-8") as file:
        json.dump(storage_data, file, indent=2)


def hash_password(plain_password):
    return hashlib.sha256(plain_password.encode("utf-8")).hexdigest()


def create_group(group_name):
    storage = load_storage()
    for group in storage["groups"]:
        if group["name"] == group_name:
            return group

    group_id = storage["next_group_id"]
    storage["next_group_id"] += 1

    group_record = {
        "id": group_id,
        "name": group_name,
    }
    storage["groups"].append(group_record)
    save_storage(storage)
    return group_record


def create_user(group_name, username, plain_password):
    storage = load_storage()

    for user in storage["users"]:
        if user["username"] == username:
            raise ValueError("Username already exists")

    group_record = None
    for group in storage["groups"]:
        if group["name"] == group_name:
            group_record = group
            break
    if group_record is None:
        group_record = create_group(group_name)
        storage = load_storage()

    user_id = storage["next_user_id"]
    storage["next_user_id"] += 1

    user_record = {
        "id": user_id,
        "group_id": group_record["id"],
        "username": username,
        "password_hash": hash_password(plain_password),
    }
    storage["users"].append(user_record)
    save_storage(storage)
    return user_record


def authenticate_user(username, plain_password):
    storage = load_storage()
    password_hash = hash_password(plain_password)
    for user in storage["users"]:
        if user["username"] == username and user["password_hash"] == password_hash:
            return user
    return None


def add_payload_for_user(username, payload_data, label=None):
    storage = load_storage()

    user_record = None
    for user in storage["users"]:
        if user["username"] == username:
            user_record = user
            break
    if user_record is None:
        raise ValueError("User not found")

    payload_id = storage["next_payload_id"]
    storage["next_payload_id"] += 1

    payload_record = {
        "id": payload_id,
        "user_id": user_record["id"],
        "label": label,
        "data": payload_data,
        "created_at": datetime.utcnow().isoformat() + "Z",
    }
    storage["payloads"].append(payload_record)
    save_storage(storage)
    return payload_record


def get_payloads_for_user(username):
    storage = load_storage()
    user_record = None
    for user in storage["users"]:
        if user["username"] == username:
            user_record = user
            break
    if user_record is None:
        return []

    return [
        payload
        for payload in storage["payloads"]
        if payload["user_id"] == user_record["id"]
    ]
