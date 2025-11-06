"""
Chat experience improvements and streamlined features.
"""
import json
import logging
import re
from typing import Any, Dict, List, Optional, Set

from .database import Database
from .tools import ToolContext, ok, err
from .utils import epoch_ms

logger = logging.getLogger(__name__)


class ChatFormatter:
    """Format chat messages for better readability."""

    @staticmethod
    def format_message(message: Dict[str, Any], include_metadata: bool = True) -> str:
        """Format a single message for display."""
        role_emoji = {
            "user": "👤",
            "assistant": "🤖",
            "system": "⚙️"
        }

        emoji = role_emoji.get(message["role"], "💬")
        agent = message.get("agent", "unknown")
        content = message["content"]

        if include_metadata:
            timestamp = message.get("created_at", 0)
            time_str = f" ({timestamp})" if timestamp else ""
            return f"{emoji} [{message['role']}:{agent}]{time_str} {content}"
        else:
            return f"{emoji} {agent}: {content}"

    @staticmethod
    def format_conversation(messages: List[Dict[str, Any]], compact: bool = False) -> str:
        """Format a conversation thread."""
        if not messages:
            return "No messages in conversation."

        formatted = []
        for msg in messages:
            formatted.append(ChatFormatter.format_message(msg, include_metadata=not compact))

        return "\n".join(formatted)


class MessageProcessor:
    """Process and enhance messages."""

    @staticmethod
    def extract_mentions(content: str) -> List[str]:
        """Extract @mentions from message content."""
        mention_pattern = r'@(\w+)'
        return re.findall(mention_pattern, content)

    @staticmethod
    def extract_hashtags(content: str) -> List[str]:
        """Extract #hashtags from message content."""
        hashtag_pattern = r'#(\w+)'
        return re.findall(hashtag_pattern, content)

    @staticmethod
    def extract_links(content: str) -> List[str]:
        """Extract URLs from message content."""
        url_pattern = r'https?://[^\s]+'
        return re.findall(url_pattern, content)

    @staticmethod
    def enhance_message(content: str) -> Dict[str, Any]:
        """Extract structured data from message content."""
        return {
            "original_content": content,
            "mentions": MessageProcessor.extract_mentions(content),
            "hashtags": MessageProcessor.extract_hashtags(content),
            "links": MessageProcessor.extract_links(content),
            "word_count": len(content.split()),
            "char_count": len(content)
        }


def get_active_conversation(ctx: ToolContext, project_id: int, limit: int = 20) -> Dict:
    """Get the most recent active conversation with enhanced formatting."""
    try:
        messages = ctx.db.get_recent_messages(project_id, limit)

        if not messages:
            return ok({
                "conversation": "No recent messages",
                "message_count": 0,
                "participants": []
            })

        # Get unique participants
        participants = list(set(msg["agent"] for msg in messages))

        # Format conversation
        formatted = ChatFormatter.format_conversation(messages, compact=True)

        # Get conversation metadata
        latest_ts = max(msg["created_at"] for msg in messages) if messages else 0
        oldest_ts = min(msg["created_at"] for msg in messages) if messages else 0

        return ok({
            "conversation": formatted,
            "message_count": len(messages),
            "participants": participants,
            "latest_message_time": latest_ts,
            "conversation_span_ms": latest_ts - oldest_ts,
            "retrieved_at": epoch_ms()
        })

    except Exception as e:
        logger.error(f"Error getting active conversation: {e}")
        return err("INTERNAL_ERROR", f"Failed to get conversation: {str(e)}")


def send_enhanced_message(ctx: ToolContext, project_id: int, agent: str, role: str,
                         content: str, metadata: Optional[Dict[str, Any]] = None) -> Dict:
    """Send a message with enhanced processing and metadata extraction."""
    try:
        # Process message content
        enhanced = MessageProcessor.enhance_message(content)

        # Store enhanced metadata if provided
        if metadata:
            enhanced.update(metadata)

        # Add message to database
        msg_id = ctx.db.add_message(
            project_id=project_id,
            agent=agent,
            role=role,
            content=content
        )

        # Store enhanced metadata separately if needed
        # For now, we'll just return it in the response

        return ok({
            "message_id": msg_id,
            "content": content,
            "enhanced_data": enhanced,
            "sent_at": epoch_ms()
        })

    except Exception as e:
        logger.error(f"Error sending enhanced message: {e}")
        return err("INTERNAL_ERROR", f"Failed to send message: {str(e)}")


def get_conversation_context(ctx: ToolContext, project_id: int, focus_agent: str,
                           context_messages: int = 10) -> Dict:
    """Get conversation context focused on a specific agent."""
    try:
        # Get recent messages
        all_messages = ctx.db.get_recent_messages(project_id, context_messages * 2)

        if not all_messages:
            return ok({
                "context": f"No conversation history for {focus_agent}",
                "focus_agent": focus_agent,
                "related_messages": []
            })

        # Filter for messages involving the focus agent
        related_messages = []
        agent_messages = []

        for msg in all_messages:
            # Direct messages from the agent
            if msg["agent"] == focus_agent:
                agent_messages.append(msg)

            # Messages mentioning the agent
            enhanced = MessageProcessor.enhance_message(msg["content"])
            if focus_agent in enhanced["mentions"] or focus_agent.lower() in msg["content"].lower():
                related_messages.append(msg)

        # Get the most relevant context
        context_msgs = (agent_messages + related_messages)[:context_messages]
        context_msgs.sort(key=lambda x: x["created_at"])

        # Format context
        context_text = ChatFormatter.format_conversation(context_msgs, compact=True)

        return ok({
            "context": context_text,
            "focus_agent": focus_agent,
            "agent_message_count": len(agent_messages),
            "related_message_count": len(related_messages),
            "context_messages": context_msgs,
            "generated_at": epoch_ms()
        })

    except Exception as e:
        logger.error(f"Error getting conversation context: {e}")
        return err("INTERNAL_ERROR", f"Failed to get context: {str(e)}")


def suggest_next_actions(ctx: ToolContext, project_id: int) -> Dict:
    """Suggest next actions based on recent conversation activity."""
    try:
        # Get recent activity
        recent_messages = ctx.db.get_recent_messages(project_id, 10)

        if not recent_messages:
            return ok({
                "suggestions": ["Start a new conversation", "Set agent status", "Share project documentation"],
                "reasoning": "No recent activity detected"
            })

        # Analyze recent activity
        participants = set(msg["agent"] for msg in recent_messages)
        roles = set(msg["role"] for msg in recent_messages)

        # Extract mentions and hashtags from recent messages
        all_mentions = set()
        all_hashtags = set()

        for msg in recent_messages:
            enhanced = MessageProcessor.enhance_message(msg["content"])
            all_mentions.update(enhanced["mentions"])
            all_hashtags.update(enhanced["hashtags"])

        # Generate suggestions based on analysis
        suggestions = []

        if len(participants) == 1:
            suggestions.append("Invite other agents to join the conversation")

        if "user" in roles and "assistant" not in roles:
            suggestions.append("Get assistant response to user queries")

        if all_mentions:
            suggestions.append(f"Follow up with mentioned agents: {', '.join(all_mentions)}")

        if all_hashtags:
            suggestions.append(f"Continue discussion on topics: {', '.join(all_hashtags)}")

        # Check for questions
        questions = [msg for msg in recent_messages if "?" in msg["content"]]
        if questions:
            suggestions.append("Respond to pending questions")

        # Default suggestions
        if not suggestions:
            suggestions = [
                "Continue the conversation",
                "Summarize recent progress",
                "Share relevant documentation"
            ]

        return ok({
            "suggestions": suggestions[:5],  # Limit to 5 suggestions
            "analysis": {
                "participant_count": len(participants),
                "participants": list(participants),
                "role_types": list(roles),
                "mentions_found": list(all_mentions),
                "hashtags_found": list(all_hashtags),
                "question_count": len(questions)
            },
            "generated_at": epoch_ms()
        })

    except Exception as e:
        logger.error(f"Error generating suggestions: {e}")
        return err("INTERNAL_ERROR", f"Failed to generate suggestions: {str(e)}")


def create_conversation_template(ctx: ToolContext, project_id: int, template_type: str) -> Dict:
    """Create conversation templates for common scenarios."""
    templates = {
        "standup": {
            "title": "Daily Standup",
            "messages": [
                {"role": "system", "content": "🗓️ Daily standup meeting started"},
                {"role": "user", "content": "What did you work on yesterday?"},
                {"role": "user", "content": "What are you planning to work on today?"},
                {"role": "user", "content": "Any blockers or challenges?"}
            ]
        },
        "brainstorm": {
            "title": "Brainstorming Session",
            "messages": [
                {"role": "system", "content": "💡 Brainstorming session started"},
                {"role": "user", "content": "Let's generate ideas for: [TOPIC]"},
                {"role": "user", "content": "What are the key requirements?"},
                {"role": "user", "content": "What are potential solutions?"}
            ]
        },
        "review": {
            "title": "Code/Work Review",
            "messages": [
                {"role": "system", "content": "👀 Review session started"},
                {"role": "user", "content": "Please review: [ITEM]"},
                {"role": "user", "content": "What works well?"},
                {"role": "user", "content": "What could be improved?"},
                {"role": "user", "content": "Any security or performance concerns?"}
            ]
        },
        "planning": {
            "title": "Sprint Planning",
            "messages": [
                {"role": "system", "content": "📋 Sprint planning started"},
                {"role": "user", "content": "What are our goals for this sprint?"},
                {"role": "user", "content": "How should we prioritize tasks?"},
                {"role": "user", "content": "Who will work on what?"}
            ]
        }
    }

    if template_type not in templates:
        return err("INVALID_REQUEST", f"Unknown template type: {template_type}")

    template = templates[template_type]

    return ok({
        "template": template,
        "usage_instructions": f"Use this template to start a {template['title'].lower()}",
        "available_templates": list(templates.keys()),
        "generated_at": epoch_ms()
    })


# Export chat improvement functions
CHAT_TOOLS = {
    "get_active_conversation": get_active_conversation,
    "send_enhanced_message": send_enhanced_message,
    "get_conversation_context": get_conversation_context,
    "suggest_next_actions": suggest_next_actions,
    "create_conversation_template": create_conversation_template,
}