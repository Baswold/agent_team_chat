# AI Cognition Tools

Advanced capabilities for AI assistants using the Agent Team Chat MCP server.

## Overview

These tools are designed to enhance AI assistant capabilities by providing:

1. **Memory & Knowledge Graph** - Store and retrieve important context
2. **Structured Reasoning** - Track complex problem-solving processes
3. **Task Planning** - Manage multi-step work with dependencies
4. **Decision Tracking** - Record and revisit key decisions
5. **Pattern Library** - Save and reuse proven solutions

## Tools Reference

### Memory & Knowledge Graph

#### `store_memory`
Store important information in the agent's memory.

```json
{
  "agent": "claude",
  "project_id": 1,
  "key": "user_prefers_dark_mode",
  "content": "User mentioned they prefer dark mode UI",
  "tags": ["preference", "ui"],
  "importance": 7
}
```

**When to use:**
- Remembering user preferences
- Storing important context for later
- Capturing key insights or facts

#### `recall_memories`
Retrieve memories based on search criteria.

```json
{
  "agent": "claude",
  "project_id": 1,
  "query": "dark mode",
  "tags": ["preference"],
  "min_importance": 5,
  "limit": 10
}
```

**When to use:**
- Before making decisions, check if relevant context exists
- When user references something from earlier
- To maintain consistency across conversations

#### `link_memories`
Create connections between related memories to build a knowledge graph.

```json
{
  "agent": "claude",
  "from_memory_id": 42,
  "to_memory_id": 43,
  "relationship": "supports"
}
```

**Relationship types:**
- `supports` - One memory supports another
- `contradicts` - Memories are in conflict
- `extends` - One memory extends/builds on another
- `requires` - One memory requires another for context
- `relates_to` - General relationship

#### `get_memory_graph`
Explore how memories are connected.

```json
{
  "agent": "claude",
  "project_id": 1,
  "root_memory_id": 42,
  "depth": 2
}
```

**Use cases:**
- Understanding complex topics with interconnected facts
- Tracing reasoning chains
- Finding related context

---

### Structured Reasoning

#### `create_reasoning_session`
Start a formal reasoning process for complex problems.

```json
{
  "agent": "claude",
  "project_id": 1,
  "goal": "Determine best database architecture for high-scale system",
  "context": "Need to handle 1M+ requests/sec, ACID compliance required"
}
```

**When to use:**
- Facing complex architectural decisions
- Debugging difficult issues
- Analyzing trade-offs

#### `add_reasoning_step`
Add a step to your reasoning process.

```json
{
  "session_id": 1,
  "step_type": "hypothesis",
  "content": "PostgreSQL with read replicas could handle the load",
  "confidence": 0.7
}
```

**Step types:**
- `hypothesis` - Potential solution or explanation
- `evidence` - Supporting or contradicting data
- `analysis` - Breaking down the problem
- `conclusion` - Determination made
- `question` - Something needing clarification
- `assumption` - Underlying assumptions

#### `get_reasoning_session`
Review a reasoning session and all its steps.

```json
{
  "session_id": 1
}
```

#### `conclude_reasoning`
End a reasoning session with your final conclusion.

```json
{
  "session_id": 1,
  "conclusion": "Use PostgreSQL with pgpool-II for connection pooling and 3 read replicas",
  "confidence": 0.85
}
```

---

### Task Planning

#### `create_task_plan`
Create a plan for multi-step work.

```json
{
  "agent": "claude",
  "project_id": 1,
  "goal": "Implement user authentication system",
  "description": "Full OAuth2 implementation with refresh tokens"
}
```

#### `add_task_to_plan`
Add a task to your plan with optional dependencies.

```json
{
  "plan_id": 1,
  "title": "Implement token refresh endpoint",
  "description": "Create /auth/refresh endpoint that validates refresh tokens",
  "estimated_effort": 5,
  "dependencies": [2, 3],
  "tags": ["backend", "security"]
}
```

**Dependencies:** Task IDs that must complete before this task

#### `update_task_status`
Update task progress.

```json
{
  "task_id": 5,
  "status": "completed",
  "actual_effort": 6,
  "notes": "Took longer due to edge cases in token validation"
}
```

**Valid statuses:**
- `pending` - Not started
- `in_progress` - Currently working on
- `blocked` - Cannot proceed
- `completed` - Done
- `skipped` - Intentionally skipped

#### `get_task_plan`
View complete plan with all tasks.

```json
{
  "plan_id": 1,
  "include_completed": true
}
```

**Returns:**
- All tasks in topological order (dependencies first)
- Progress statistics
- Completion percentage

#### `get_next_tasks`
Get tasks ready to work on (dependencies satisfied).

```json
{
  "plan_id": 1
}
```

**Use this to:** Know what you can work on next

---

### Decision Tracking

#### `record_decision`
Record an important decision with rationale.

```json
{
  "agent": "claude",
  "project_id": 1,
  "decision": "Use TypeScript instead of JavaScript",
  "rationale": "Type safety will catch bugs early and improve maintainability",
  "alternatives": ["JavaScript with JSDoc", "Flow"],
  "impact": "All developers need TypeScript knowledge, build step required",
  "reversible": false
}
```

**When to use:**
- Making architectural choices
- Selecting technologies or approaches
- Establishing team conventions

#### `get_decisions`
Retrieve past decisions.

```json
{
  "agent": "claude",
  "project_id": 1,
  "query": "typescript",
  "limit": 20
}
```

**Use this to:**
- Avoid revisiting settled questions
- Understand why things are the way they are
- Check for conflicting decisions

#### `update_decision_status`
Update decision status as things evolve.

```json
{
  "decision_id": 7,
  "status": "validated",
  "outcome": "Type safety has prevented numerous bugs in production"
}
```

**Valid statuses:**
- `active` - Currently in effect
- `reversed` - Decision was reversed
- `validated` - Proven to be good choice
- `superseded` - Replaced by newer decision

---

### Pattern Library

#### `save_pattern`
Save a reusable pattern or solution.

```json
{
  "agent": "claude",
  "name": "Repository Pattern",
  "category": "architecture",
  "description": "Data access abstraction layer",
  "solution": "Create repository interface with concrete implementations for each data source",
  "when_to_use": "When you need to abstract database access and support multiple data sources",
  "examples": [
    "UserRepository with PostgreSQL and MongoDB implementations",
    "ProductRepository with SQL and Redis cache"
  ],
  "tags": ["database", "abstraction", "clean-architecture"]
}
```

**Categories:**
- `code` - Code patterns and snippets
- `architecture` - Architectural patterns
- `debugging` - Debugging techniques
- `communication` - Communication patterns
- `testing` - Testing strategies

#### `find_patterns`
Search the pattern library.

```json
{
  "category": "architecture",
  "query": "database",
  "tags": ["abstraction"],
  "limit": 10
}
```

**Use this to:**
- Find proven solutions for current problem
- Discover best practices
- Maintain consistency across projects

#### `use_pattern`
Mark a pattern as used (increments usage counter).

```json
{
  "pattern_id": 15
}
```

**Why:** Helps identify most valuable patterns

---

## Example Workflows

### Workflow 1: Complex Problem Solving

```
1. create_reasoning_session()
   ├─ goal: "Choose optimal caching strategy"
   └─ context: "High read load, eventual consistency OK"

2. add_reasoning_step()
   ├─ type: "hypothesis"
   └─ content: "Redis could handle the load"

3. add_reasoning_step()
   ├─ type: "evidence"
   └─ content: "Redis benchmarks show 100k+ ops/sec"

4. add_reasoning_step()
   ├─ type: "question"
   └─ content: "What's our budget for Redis hosting?"

5. conclude_reasoning()
   ├─ conclusion: "Use Redis with TTL-based invalidation"
   └─ confidence: 0.8

6. record_decision()
   ├─ decision: "Implement Redis caching layer"
   └─ rationale: "Meets performance needs within budget"

7. store_memory()
   ├─ key: "caching_decision_2024"
   └─ content: "Chose Redis after analyzing requirements"
```

### Workflow 2: Project Implementation

```
1. create_task_plan()
   └─ goal: "Build user dashboard"

2. add_task_to_plan()
   ├─ title: "Design database schema"
   └─ dependencies: []

3. add_task_to_plan()
   ├─ title: "Create API endpoints"
   └─ dependencies: [task_1_id]

4. add_task_to_plan()
   ├─ title: "Build frontend components"
   └─ dependencies: [task_2_id]

5. get_next_tasks()
   └─ Returns: [task_1] (ready to start)

6. update_task_status(task_1, "in_progress")

7. update_task_status(task_1, "completed")

8. get_next_tasks()
   └─ Returns: [task_2] (now unblocked)
```

### Workflow 3: Knowledge Building

```
1. store_memory()
   ├─ key: "user_likes_python"
   └─ tags: ["preference", "language"]

2. store_memory()
   ├─ key: "user_experienced_with_django"
   └─ tags: ["skill", "framework"]

3. link_memories()
   ├─ from: memory_1
   ├─ to: memory_2
   └─ relationship: "relates_to"

4. Later... recall_memories()
   ├─ query: "python"
   └─ Returns: Both memories + their connection

5. get_memory_graph()
   └─ Returns: Visual representation of knowledge
```

---

## Best Practices

### Memory Management
- Use descriptive keys (e.g., `user_prefers_dark_mode` not `pref1`)
- Rate importance honestly (1-10 scale)
- Tag generously for easier retrieval
- Link related memories to build context

### Reasoning Sessions
- Create sessions for non-trivial decisions
- Track both supporting and contradicting evidence
- Record confidence levels honestly
- Document assumptions explicitly
- Conclude formally with confidence rating

### Task Planning
- Break large tasks into smaller ones
- Use dependencies to enforce order
- Update status promptly
- Record actual vs estimated effort
- Add notes when tasks diverge from plan

### Decision Tracking
- Record alternatives considered (shows thoroughness)
- Explain rationale clearly for future reference
- Mark reversibility honestly
- Update status as outcomes become clear
- Link to reasoning sessions when applicable

### Pattern Library
- Write clear "when to use" guidance
- Include concrete examples
- Tag comprehensively
- Keep solutions concise but complete
- Update usage counter when applying patterns

---

## Integration Tips

### For AI Assistants

**Before making decisions:**
```
1. recall_memories() - Check for relevant context
2. get_decisions() - Check for existing decisions
3. find_patterns() - Look for applicable patterns
```

**When solving complex problems:**
```
1. create_reasoning_session()
2. Add steps as you think through it
3. conclude_reasoning()
4. record_decision() with your choice
5. save_pattern() if solution is reusable
```

**For long-running projects:**
```
1. create_task_plan()
2. Break down into tasks with dependencies
3. get_next_tasks() to know what to work on
4. Store memories for important discoveries
5. Record decisions as you make them
```

---

## Database Schema

### Tables Created

- `memories` - Stored knowledge
- `memory_links` - Knowledge graph connections
- `reasoning_sessions` - Reasoning processes
- `reasoning_steps` - Individual reasoning steps
- `task_plans` - High-level task plans
- `plan_tasks` - Individual tasks
- `task_dependencies` - Task relationships
- `decisions` - Tracked decisions
- `patterns` - Reusable patterns

All tables include proper indexes for performance and foreign key constraints for data integrity.

---

## Performance Considerations

- Memories are indexed by agent, project, and importance
- Full-text search on memory content and decision text
- Task dependencies use proper indexes for fast queries
- Pattern usage tracking helps identify valuable patterns
- All timestamps use SQLite's CURRENT_TIMESTAMP

---

## Future Enhancements

Potential additions:
- Memory embeddings for semantic search
- Reasoning session templates
- Task effort prediction based on history
- Decision impact tracking over time
- Pattern effectiveness metrics
- Cross-project knowledge sharing
- Automated memory consolidation
- Confidence calibration tracking

---

## Testing

Run the schema test:
```bash
python simple_test.py
```

This verifies all tables can be created and basic operations work.
