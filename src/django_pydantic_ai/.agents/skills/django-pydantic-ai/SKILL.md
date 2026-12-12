---
name: django-pydantic-ai
description: Official django-pydantic-ai usage guidance. Use when integrating or troubleshooting django-pydantic-ai in a Django project, including the Django-backed Pydantic AI Harness memory store (Directory, DjangoModelStore), persisting and restoring Pydantic AI conversations, querying token usage, and the migrations and system checks of its apps.
---

# django-pydantic-ai

Official django-pydantic-ai skill for using the library's current APIs and
conventions in Django projects.

Use this skill when changing a Django application where `django-pydantic-ai` is
already installed. It describes consumer-side integration and usage; do not
modify the django-pydantic-ai library itself unless the user asks to change the
library.

## Quick Reference

- Add `django_pydantic_ai.memory` and/or `django_pydantic_ai.conversations` to
  `INSTALLED_APPS` and run `migrate`; see [Install](#install).
- Persistent agent memory: `DjangoModelStore(directory)` passed to the Harness
  `Memory` capability; see [Memory](#memory).
- Persist a run's conversation with `Conversation.objects.save_conversation`
  (`asave_conversation` in async code) and restore it with
  `Conversation.objects.get_conversation`; see [Conversations](#conversations).
- Query token usage through the `Conversation` model's columns, such as
  `input_tokens` and `output_tokens`.
- There are no settings and no extras.

## Install

```console
pip install django-pydantic-ai
```

It needs Python 3.12+ and Django 6.1+, and installs `pydantic-ai-slim` and
`pydantic-ai-harness`. Install the model provider packages your agents need
(for example `pydantic-ai-slim[openai]`) separately.

Add only the apps you use; each is independent:

```python
INSTALLED_APPS = [
    # ...
    "django_pydantic_ai.conversations",
    "django_pydantic_ai.memory",
]
```

Then create their tables with `python manage.py migrate`. The app labels are
`conversations` and `memory`, so their migrations run as
`python manage.py migrate memory`, for example.

## Memory

`django_pydantic_ai.memory.store.DjangoModelStore` implements the Pydantic AI
Harness memory store on Django models. Each store is bound to one
`django_pydantic_ai.memory.models.Directory`, the isolation boundary for its
files and operation receipts: create one directory per user, tenant or agent
whose memory must not be shared.

```python
from pydantic_ai import Agent
from pydantic_ai_harness.memory import Memory

from django_pydantic_ai.memory.models import Directory
from django_pydantic_ai.memory.store import DjangoModelStore


async def create_agent(model: str, user_id: int) -> Agent:
    directory, _ = await Directory.objects.aget_or_create(name=f"user:{user_id}")
    return Agent(model, capabilities=[Memory(store=DjangoModelStore(directory))])
```

In synchronous code, use `Directory.objects.get_or_create` instead; the rest is
the same. `Directory.name` is unique.

The `Memory` capability calls the store; application code rarely does. The
store's methods (`read`, `write`, `delete`, `list_paths`, `search`,
`get_operation`) are all `async`. Their behavior:

- Each write's version is the SHA-256 hex digest of the content, so identical
  content has the same version, even in different directories.
- `expected_version=None` requires that the path does not exist yet, for writes
  and deletes. Otherwise the stored file must still have that version. A
  mismatch raises `pydantic_ai_harness.memory.MemoryConflictError` and changes
  nothing.
- Deletes return `None` as the version.
- A write or delete with a `MemoryOperation` records a receipt; repeating the
  same operation returns the recorded result with `replayed=True`. Reusing an
  operation ID with different arguments raises `MemoryOperationConflictError`.
- `list_paths` and `search` reject invalid prefixes with `ValueError`.

The data lives in the `Directory`, `StoredMemoryFile` and `Receipt` models.
Read them freely (for example in the admin or a report), but write memory
through the store, so versions and receipts stay consistent. Deleting a
`Directory` deletes its files and receipts in the database (`DB_CASCADE`), so
no Django signals fire for them.

## Conversations

`django_pydantic_ai.conversations.models.Conversation` stores a
`pydantic_ai.conversation.Conversation`, one row per `conversation_id`. Its
manager converts between the two:

```python
from asgiref.sync import sync_to_async
from pydantic_ai import Agent

from django_pydantic_ai.conversations.models import Conversation


async def chat(agent: Agent, conversation_id: str | None, prompt: str) -> str:
    conversation = None
    if conversation_id is not None:
        conversation = await sync_to_async(Conversation.objects.get_conversation)(conversation_id)
    result = await agent.run(prompt, conversation=conversation)
    await Conversation.objects.asave_conversation(result.conversation)
    return result.output
```

- `save_conversation(conversation)` / `asave_conversation(conversation)` create
  or update the row with that `conversation_id` and return the Django
  `Conversation` instance.
- `get_conversation(conversation_id)` returns the reconstructed Pydantic AI
  `Conversation`, with its messages, accumulated usage and deferred tool
  requests. It is synchronous only: wrap it in `sync_to_async` in async code.
  It raises `Conversation.DoesNotExist` for an unknown ID and
  `pydantic.ValidationError` if the stored JSON no longer validates.
- Saving replaces the stored state with the given conversation; it does not
  merge with what is already stored.

Usage counters are columns, so they can be read and filtered directly:
`input_tokens`, `output_tokens`, `cache_read_tokens`, `cache_write_tokens`,
`cache_write_1h_tokens`, `output_reasoning_tokens`, `input_audio_tokens`,
`cache_audio_read_tokens`, `output_audio_tokens`, `audio_seconds`,
`unmeasured_requests`, `requests`, `tool_calls`, and `cost` (a nullable
`Decimal`). Other usage details are in the `details` JSON field, and the
history in `messages`.

```python
Conversation.objects.filter(input_tokens__gte=1000).order_by("-cost")
```

## Pitfalls

- On SQLite, `manage.py check` warns `fields.W163` and `models.W046` because
  SQLite does not support the column and table comments these models declare.
  They are harmless; silence them with
  `SILENCED_SYSTEM_CHECKS = ["fields.W163", "models.W046"]` if needed.
- Do not share one `DjangoModelStore` across users or tenants: every operation
  is scoped to the directory it was created with.
- `migrate` takes the app labels `memory` and `conversations`, not
  `django_pydantic_ai`.

For the complete reference, consult the installed package's README and source.
