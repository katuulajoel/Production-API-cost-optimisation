# Production API Cost Optimization Challenge

## Overview

Debug a production AI chatbot that experienced a 40x cost explosion despite no code changes or user growth. Your goal is to identify and fix multiple subtle bugs across several modules that cause exponential cost increases without throwing errors.

## Problem Statement

Your AI chatbot launched 2 weeks ago. Everything appears to work perfectly: users are happy, tests pass, and logs show no errors. However, API costs exploded from $350 in week 1 to $14,000 in week 2 with the same number of users and features.

**Cost Trend:**
- Week 1: $350 in API costs
- Week 2: $14,000 in API costs (40x increase)

There are multiple production bugs causing this cost explosion across these modules:
- `conversation_manager.py` - Context management allowing unbounded conversation growth
- `cache.py` - Caching mechanism that appears to work but achieves 0% hit rate
- `openai_client.py` - Fallback logic using expensive models instead of cheaper alternatives
- `cost_tracker.py` - Cost tracking and estimation bugs

## Success Criteria

Your implementation will be evaluated on these criteria:
- **Context management**: Long conversations stay under $0.10 per request
- **Cache effectiveness**: Achieves 50%+ hit rate on duplicate queries
- **Cache stability**: Uses stable string keys instead of hash()
- **Fallback efficiency**: Uses cheaper model (gpt-4.1-mini) than primary (gpt-4.1)
- **Token control**: Context trimmed to MAX_CONTEXT_MESSAGES (10 messages)
- **Cost tracking**: Costs properly calculated and accumulated
- **Test passage**: All test cases pass

## Time Limit

30 minutes

## Three Bugs

### Bug 1: Unbounded Context Growth

**Issue:** Conversation history grows indefinitely without trimming. After 50 messages, the context contains thousands of tokens, causing exponential cost increases.
---

### Bug 2: Ineffective Caching

**Issue:** Cache hit rate is 0% even with identical questions. Uses Python's `hash()` function which is not stable across sessions and prone to collisions.
---

### Bug 3: Expensive Fallback

**Issue:** Error handling triggers a "fallback" that calls the same expensive model twice instead of using a cheaper alternative. Additionally, costs and request counts aren't tracked properly.
---
