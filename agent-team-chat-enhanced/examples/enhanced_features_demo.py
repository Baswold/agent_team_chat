#!/usr/bin/env python3
"""
Enhanced Features Demo

This script demonstrates the new enhanced features added to the Agent Team Chat system:

1. Performance monitoring and optimization
2. Enhanced tools (batch operations, analytics, summaries)
3. Chat improvements (formatting, context, suggestions)
4. Advanced search and filtering
5. Conversation templates

Run this demo to see all the enhanced features in action.
"""

import asyncio
import sys
import os
from typing import Dict, Any

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent_team_chat.database import Database
from agent_team_chat.tools import ToolContext, create_project, send_message, set_agent_status
from agent_team_chat.enhanced_tools import (
    batch_send_messages, get_conversation_summary, search_messages_advanced,
    get_agent_analytics, get_performance_metrics
)
from agent_team_chat.chat_improvements import (
    get_active_conversation, get_conversation_context, suggest_next_actions,
    create_conversation_template
)


def demo_enhanced_features():
    """Demonstrate all enhanced features."""
    print("🚀 Agent Team Chat Enhanced Features Demo")
    print("=" * 60)

    # Setup
    db = Database(":memory:")  # Use in-memory DB for demo
    ctx = ToolContext(db=db, image_dir="./images", rate_capacity=20, rate_interval=60)

    # 1. Create project
    print("\n1. Creating project and setting up team...")
    project_result = create_project(ctx, name="Enhanced Features Demo",
                                  description="Demonstrating all the new enhanced features")

    if not project_result["success"]:
        print(f"❌ Failed to create project: {project_result}")
        return

    project_id = project_result["project_id"]
    print(f"✅ Created project: {project_id}")

    # 2. Set up multiple agents
    agents = [
        ("DevAgent", "active", {"role": "Developer", "expertise": "Backend"}),
        ("QAAgent", "active", {"role": "QA Engineer", "expertise": "Testing"}),
        ("ProductAgent", "active", {"role": "Product Manager", "expertise": "Strategy"}),
        ("DesignAgent", "active", {"role": "UI/UX Designer", "expertise": "Frontend"})
    ]

    for agent_id, status, details in agents:
        set_agent_status(ctx, project_id=project_id, agent=agent_id, status=status, details=details)

    print(f"✅ Set up {len(agents)} team members")

    # 3. Demonstrate batch message sending
    print("\n2. Demonstrating batch message operations...")

    batch_messages = [
        {"agent": "DevAgent", "role": "assistant", "content": "Starting the sprint planning session. What are our priorities?"},
        {"agent": "ProductAgent", "role": "assistant", "content": "We need to focus on the user authentication feature. It's blocking other work."},
        {"agent": "QAAgent", "role": "assistant", "content": "I can start preparing test cases for the auth flow. @DevAgent what's the timeline?"},
        {"agent": "DesignAgent", "role": "assistant", "content": "I have mockups ready for the login/signup screens. Should I share them?"},
        {"agent": "DevAgent", "role": "assistant", "content": "Perfect! @DesignAgent please share. @QAAgent I estimate 3 days for core auth."}
    ]

    batch_result = batch_send_messages(ctx, project_id, batch_messages)
    if batch_result["success"]:
        print(f"✅ Batch sent {batch_result['total_sent']} messages successfully")
        if batch_result['total_failed'] > 0:
            print(f"⚠️  {batch_result['total_failed']} messages failed")
    else:
        print(f"❌ Batch send failed: {batch_result}")

    # 4. Demonstrate conversation summary
    print("\n3. Getting conversation summary...")
    summary_result = get_conversation_summary(ctx, project_id, hours=1)
    if summary_result["success"]:
        print(f"📊 Summary: {summary_result['summary']}")
        print(f"   - {summary_result['message_count']} messages from {summary_result['agent_count']} agents")
        print(f"   - Total characters: {summary_result['total_characters']}")
        print(f"   - Agent activity: {list(summary_result['agent_activity'].keys())}")
    else:
        print(f"❌ Summary failed: {summary_result}")

    # 5. Demonstrate advanced search
    print("\n4. Testing advanced search capabilities...")
    search_result = search_messages_advanced(ctx, project_id, "auth", {
        "agent": "DevAgent",
        "limit": 10
    })
    if search_result["success"]:
        print(f"🔍 Found {search_result['count']} messages about 'auth' from DevAgent")
        for msg in search_result["results"][:2]:  # Show first 2
            print(f"   - {msg['agent']}: {msg['content'][:50]}...")
    else:
        print(f"❌ Search failed: {search_result}")

    # 6. Demonstrate agent analytics
    print("\n5. Getting agent analytics...")
    analytics_result = get_agent_analytics(ctx, project_id, "DevAgent", days=1)
    if analytics_result["success"]:
        print(f"📈 DevAgent Analytics:")
        print(f"   - {analytics_result['message_count']} messages")
        print(f"   - Average message length: {analytics_result['avg_message_length']:.1f} chars")
        print(f"   - Role distribution: {list(analytics_result['role_statistics'].keys())}")
    else:
        print(f"❌ Analytics failed: {analytics_result}")

    # 7. Demonstrate chat improvements
    print("\n6. Demonstrating chat improvements...")

    # Get active conversation
    convo_result = get_active_conversation(ctx, project_id, limit=10)
    if convo_result["success"]:
        print(f"💬 Active Conversation ({convo_result['message_count']} messages):")
        print("   " + "\n   ".join(convo_result["conversation"].split("\n")[:3]))  # Show first 3 lines
        print(f"   Participants: {', '.join(convo_result['participants'])}")

    # Get conversation context for specific agent
    context_result = get_conversation_context(ctx, project_id, "QAAgent", context_messages=5)
    if context_result["success"]:
        print(f"\n🎯 Context for QAAgent:")
        print(f"   - {context_result['agent_message_count']} direct messages")
        print(f"   - {context_result['related_message_count']} related messages")

    # Get suggestions for next actions
    suggestions_result = suggest_next_actions(ctx, project_id)
    if suggestions_result["success"]:
        print(f"\n💡 Suggested next actions:")
        for i, suggestion in enumerate(suggestions_result["suggestions"][:3], 1):
            print(f"   {i}. {suggestion}")

    # 8. Demonstrate conversation templates
    print("\n7. Creating conversation templates...")

    template_types = ["standup", "brainstorm", "review"]
    for template_type in template_types:
        template_result = create_conversation_template(ctx, project_id, template_type)
        if template_result["success"]:
            template = template_result["template"]
            print(f"📋 {template['title']} template: {len(template['messages'])} starter messages")

    # 9. Demonstrate performance monitoring
    print("\n8. Performance monitoring results...")

    perf_result = get_performance_metrics(ctx)
    if perf_result["success"]:
        print(f"⚡ Performance Metrics:")

        perf_stats = perf_result["performance_stats"]
        if perf_stats:
            print(f"   - Operations monitored: {len(perf_stats)}")
            for op_name, stats in list(perf_stats.items())[:3]:  # Show first 3
                print(f"   - {op_name}: {stats['count']} calls, avg {stats['avg']:.3f}s")

        slow_ops = perf_result["slow_operations"]
        if slow_ops:
            print(f"   - {len(slow_ops)} slow operations detected")
        else:
            print("   - No slow operations detected 🎉")

        db_stats = perf_result["database_stats"]
        if "size_mb" in db_stats:
            print(f"   - Database size: {db_stats['size_mb']:.2f} MB")

    # 10. Add some more activity to make the demo more interesting
    print("\n9. Adding more team activity...")

    # Simulate a realistic conversation flow
    follow_up_messages = [
        {"agent": "QAAgent", "role": "assistant", "content": "I've created test scenarios for #authentication. Should cover happy path and edge cases."},
        {"agent": "ProductAgent", "role": "assistant", "content": "Great work team! @DevAgent @QAAgent let's sync tomorrow on implementation details."},
        {"agent": "DesignAgent", "role": "assistant", "content": "I'll work on the error state designs while you implement the core flow."},
        {"agent": "DevAgent", "role": "assistant", "content": "Perfect coordination! This is how #agile should work. 🚀"}
    ]

    batch_result2 = batch_send_messages(ctx, project_id, follow_up_messages)
    if batch_result2["success"]:
        print(f"✅ Added {batch_result2['total_sent']} more messages to the conversation")

    # Final summary
    print("\n10. Final conversation summary...")
    final_summary = get_conversation_summary(ctx, project_id, hours=1)
    if final_summary["success"]:
        print(f"🎯 Final Stats:")
        print(f"   - Total messages: {final_summary['message_count']}")
        print(f"   - Active agents: {final_summary['agent_count']}")
        print(f"   - Conversation span: {final_summary.get('conversation_span_ms', 0) / 1000:.1f} seconds")
        print(f"   - Most active agent: {max(final_summary['agent_activity'].items(), key=lambda x: x[1]['message_count'])[0]}")

    print("\n" + "=" * 60)
    print("✨ Enhanced features demo completed successfully!")
    print("\nNew capabilities demonstrated:")
    print("• Batch message operations for efficiency")
    print("• Conversation summaries and analytics")
    print("• Advanced search with filtering")
    print("• Agent performance analytics")
    print("• Smart conversation context")
    print("• AI-powered next action suggestions")
    print("• Ready-to-use conversation templates")
    print("• Real-time performance monitoring")
    print("• Enhanced chat formatting and UX")


if __name__ == "__main__":
    demo_enhanced_features()