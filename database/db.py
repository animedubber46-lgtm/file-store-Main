from datetime import datetime
from typing import Optional, List, Dict, Any
from motor.motor_asyncio import AsyncIOMotorClient

class Database:
    """MongoDB database handler with all collection operations"""

    def __init__(self, uri: str, db_name: str = "premium_bot"):
        self.client = AsyncIOMotorClient(uri)
        self.db = self.client[db_name]
        self._ensure_indexes()

    # Expose collections as properties for direct access
    @property
    def users(self):
        return self.db.users

    @property
    def premium_users(self):
        return self.db.premium_users

    @property
    def admins(self):
        return self.db.admins

    @property
    def files(self):
        return self.db.files

    @property
    def batches(self):
        return self.db.batches

    @property
    def force_sub_channels(self):
        return self.db.force_sub_channels

    @property
    def settings(self):
        return self.db.settings

    @property
    def stats(self):
        return self.db.stats

    @property
    def logs(self):
        return self.db.logs

    def _ensure_indexes(self):
        """Create necessary indexes for performance"""
        # These will be created asynchronously on connect
        pass

    # ========== Users Collection ==========
    async def add_user(self, user_id: int, username: str = None,
                       first_name: str = None, last_name: str = None):
        """Add new user to database"""
        user_data = {
            "user_id": user_id,
            "username": username,
            "first_name": first_name,
            "last_name": last_name,
            "joined_at": datetime.utcnow(),
            "is_banned": False,
            "last_activity": datetime.utcnow()
        }
        await self.db.users.update_one(
            {"user_id": user_id},
            {"$setOnInsert": user_data},
            upsert=True
        )
        return user_data

    async def get_user(self, user_id: int):
        """Get user by ID"""
        return await self.db.users.find_one({"user_id": user_id})

    async def update_user_activity(self, user_id: int):
        """Update last activity timestamp"""
        await self.db.users.update_one(
            {"user_id": user_id},
            {"$set": {"last_activity": datetime.utcnow()}}
        )

    # ========== Premium Users Collection ==========
    async def add_premium(self, user_id: int, duration_days: int = 30,
                          added_by: int = None, reason: str = None):
        """Add premium access to user"""
        expiry = datetime.utcnow()
        if duration_days > 0:
            from datetime import timedelta
            expiry = expiry + timedelta(days=duration_days)

        premium_data = {
            "user_id": user_id,
            "is_premium": True,
            "added_by": added_by,
            "added_at": datetime.utcnow(),
            "expires_at": expiry,
            "reason": reason,
            "renewals": 0
        }
        await self.db.premium_users.update_one(
            {"user_id": user_id},
            {"$set": premium_data},
            upsert=True
        )
        return premium_data

    async def remove_premium(self, user_id: int):
        """Remove premium access"""
        await self.db.premium_users.delete_one({"user_id": user_id})
        await self.db.files.delete_many({"user_id": user_id, "is_premium_only": True})

    async def get_premium(self, user_id: int):
        """Get premium status for user"""
        return await self.db.premium_users.find_one({"user_id": user_id})

    async def is_premium(self, user_id: int) -> bool:
        """Check if user has active premium"""
        prem = await self.get_premium(user_id)
        if not prem:
            return False
        if prem.get("expires_at") and prem["expires_at"] < datetime.utcnow():
            await self.remove_premium(user_id)
            return False
        return prem.get("is_premium", False)

    async def get_all_premium_users(self):
        """Get all active premium users"""
        return await self.db.premium_users.find({"is_premium": True}).to_list(None)

    # ========== Admins Collection ==========
    async def add_admin(self, user_id: int, added_by: int, permissions: List[str] = None):
        """Add admin user"""
        admin_data = {
            "user_id": user_id,
            "added_by": added_by,
            "added_at": datetime.utcnow(),
            "permissions": permissions or ["genlink", "broadcast", "batch", "fsub"],
            "is_active": True
        }
        await self.db.admins.update_one(
            {"user_id": user_id},
            {"$set": admin_data},
            upsert=True
        )
        return admin_data

    async def remove_admin(self, user_id: int):
        """Remove admin privileges"""
        await self.db.admins.delete_one({"user_id": user_id})

    async def is_admin(self, user_id: int) -> bool:
        """Check if user is admin"""
        admin = await self.db.admins.find_one({"user_id": user_id, "is_active": True})
        return admin is not None

    async def get_all_admins(self):
        """Get all admins"""
        return await self.db.admins.find({"is_active": True}).to_list(None)

    # ========== Files Collection ==========
    async def add_file(self, file_id: str, user_id: int, chat_id: int,
                       message_id: int, file_type: str, file_name: str,
                       file_size: int, mime_type: str, protected: bool = True,
                       token: str = None, batch_id: str = None,
                       custom_name: str = None):
        """Store file metadata"""
        file_data = {
            "file_id": file_id,
            "user_id": user_id,
            "chat_id": chat_id,
            "message_id": message_id,
            "file_type": file_type,
            "file_name": file_name,
            "custom_name": custom_name,
            "file_size": file_size,
            "mime_type": mime_type,
            "is_premium_only": protected,
            "access_token": token,
            "batch_id": batch_id,
            "created_at": datetime.utcnow(),
            "downloads": 0,
            "last_accessed": datetime.utcnow()
        }
        await self.db.files.insert_one(file_data)
        return file_data

    async def get_file(self, file_id: str = None, token: str = None):
        """Get file by ID or token"""
        query = {}
        if file_id:
            query["file_id"] = file_id
        elif token:
            query["access_token"] = token
        else:
            return None
        return await self.db.files.find_one(query)

    async def increment_downloads(self, file_id: str):
        """Increment download count"""
        await self.db.files.update_one(
            {"file_id": file_id},
            {"$inc": {"downloads": 1}, "$set": {"last_accessed": datetime.utcnow()}}
        )

    async def delete_file(self, file_id: str):
        """Delete file record"""
        await self.db.files.delete_one({"file_id": file_id})

    async def get_user_files(self, user_id: int):
        """Get all files uploaded by user"""
        return await self.db.files.find({"user_id": user_id}).to_list(None)

    # ========== Batches Collection ==========
    async def create_batch(self, batch_id: str, user_id: int, title: str,
                           thumbnail: str = None, file_count: int = 0):
        """Create new batch"""
        batch_data = {
            "batch_id": batch_id,
            "user_id": user_id,
            "title": title,
            "thumbnail": thumbnail,
            "file_count": file_count,
            "created_at": datetime.utcnow(),
            "downloads": 0
        }
        await self.db.batches.insert_one(batch_data)
        return batch_data

    async def add_file_to_batch(self, batch_id: str, file_id: str):
        """Add file to batch"""
        await self.db.batches.update_one(
            {"batch_id": batch_id},
            {"$push": {"files": file_id}, "$inc": {"file_count": 1}}
        )

    async def get_batch(self, batch_id: str):
        """Get batch by ID"""
        return await self.db.batches.find_one({"batch_id": batch_id})

    async def get_all_batches(self, user_id: int = None):
        """Get all batches, optionally filtered by user"""
        query = {}
        if user_id:
            query["user_id"] = user_id
        return await self.db.batches.find(query).to_list(None)

    # ========== Force Sub Collection ==========
    async def add_fsub_channel(self, channel_id: str, channel_username: str,
                                title: str, is_required: bool = True):
        """Add force-sub channel"""
        fsub_data = {
            "channel_id": channel_id,
            "channel_username": channel_username,
            "title": title,
            "is_required": is_required,
            "added_at": datetime.utcnow()
        }
        await self.db.force_sub_channels.update_one(
            {"channel_id": channel_id},
            {"$set": fsub_data},
            upsert=True
        )
        return fsub_data

    async def remove_fsub_channel(self, channel_id: str):
        """Remove force-sub channel"""
        await self.db.force_sub_channels.delete_one({"channel_id": channel_id})

    async def get_fsub_channels(self):
        """Get all required force-sub channels"""
        return await self.db.force_sub_channels.find(
            {"is_required": True}
        ).to_list(None)

    # ========== Settings Collection ==========
    async def get_setting(self, key: str, default: Any = None):
        """Get bot setting"""
        setting = await self.db.settings.find_one({"key": key})
        return setting.get("value") if setting else default

    async def set_setting(self, key: str, value: Any):
        """Set bot setting"""
        await self.db.settings.update_one(
            {"key": key},
            {"$set": {"value": value}},
            upsert=True
        )

    # ========== Statistics Collection ==========
    async def update_stats(self, stat_type: str, increment: int = 1):
        """Update bot statistics"""
        await self.db.stats.update_one(
            {"type": stat_type},
            {"$inc": {"value": increment}},
            upsert=True
        )

    async def get_stats(self):
        """Get all statistics"""
        stats = await self.db.stats.find().to_list(None)
        return {stat["type"]: stat.get("value", 0) for stat in stats}

    async def log_action(self, action: str, details: Dict[str, Any], admin_id: int = None):
        """Log admin actions"""
        log_data = {
            "action": action,
            "details": details,
            "admin_id": admin_id,
            "timestamp": datetime.utcnow()
        }
        await self.db.logs.insert_one(log_data)

    # ========== Ban/Unban ==========
    async def ban_user(self, user_id: int, reason: str = None):
        """Ban user"""
        await self.db.users.update_one(
            {"user_id": user_id},
            {"$set": {"is_banned": True, "ban_reason": reason, "banned_at": datetime.utcnow()}}
        )

    async def unban_user(self, user_id: int):
        """Unban user"""
        await self.db.users.update_one(
            {"user_id": user_id},
            {"$set": {"is_banned": False}}
        )

    async def is_banned(self, user_id: int) -> bool:
        """Check if user is banned"""
        user = await self.get_user(user_id)
        return user.get("is_banned", False) if user else False

    # Cleanup
    async def close(self):
        """Close database connection"""
        self.client.close()