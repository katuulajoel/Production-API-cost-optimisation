"""
Conversation history management.
"""

from typing import List, Dict

from config import MAX_CONTEXT_MESSAGES


class ConversationManager:
    """Manages conversation history for multiple users."""

    def __init__(self) -> None:
        self.conversations: Dict[str, List[Dict[str, str]]] = {}

    def get_history(self, user_id: str) -> List[Dict[str, str]]:
        """
        Get conversation history for a user.

        Args:
            user_id: The user identifier

        Returns:
            List of message dictionaries
        """
        history = self.conversations.get(user_id, [])
        return history[-MAX_CONTEXT_MESSAGES:]

    def add_message(self, user_id: str, role: str, content: str) -> None:
        """
        Add a message to a user's conversation history.

        Args:
            user_id: The user identifier
            role: Message role (user/assistant)
            content: Message content
        """
        if user_id not in self.conversations:
            self.conversations[user_id] = []

        self.conversations[user_id].append({"role": role, "content": content})

        # Trim to keep only the most recent messages
        if len(self.conversations[user_id]) > MAX_CONTEXT_MESSAGES:
            self.conversations[user_id] = self.conversations[user_id][-MAX_CONTEXT_MESSAGES:]

    def get_context_size(self, user_id: str) -> int:
        """
        Get the number of messages in a user's conversation.

        Args:
            user_id: The user identifier

        Returns:
            Number of messages
        """
        history = self.conversations.get(user_id, [])
        return len(history)

    def get_active_conversations_count(self) -> int:
        """Get the number of active conversations."""
        return len(self.conversations)
