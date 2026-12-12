# Contributing to django-pydantic-ai

## Setup

Install [Hatch](https://hatch.pypa.io/) 1.18 or newer. It manages every environment,
so there is no virtual environment to create or activate.

Changes must work on every Python and Django version declared in `pyproject.toml`
(Python 3.12 to 3.14, Django 6.1), and with the minimum `pydantic-ai-slim` and
`pydantic-ai-harness` versions it declares.

## Project structure

- Application code lives in `src/django_pydantic_ai/`. Each Pydantic AI or Pydantic AI
  Harness utility gets its own Django sub-app, named after it: `django_pydantic_ai.memory`
  backs `pydantic_ai_harness.memory` (a `MemoryStore` in `store.py`), and
  `django_pydantic_ai.conversations` persists `pydantic_ai.conversation.Conversation`.
  Do not put unrelated logic at the package root.
- Each sub-app owns its `apps.py`, `models.py` and `migrations/` under its own package
  folder. Their app labels are the last part of the name (`memory`, `conversations`).
- The package has no optional extras and no settings of its own.
- Tests live in `tests/`, in one folder per sub-app, and use the Django project in
  `testproj/` (SQLite in memory, `USE_TZ = True`). `manage.py` at the root runs that
  project.

## Checks

CI runs all of these:

```console
hatch test                                   # current Python
hatch test tests/memory/test_memory_store.py # a single file
hatch test --all                             # the full Python/Django matrix
hatch check code                             # Ruff lint
hatch check fmt                              # Ruff formatting
hatch check types                            # mypy and Pyrefly, strict mode
```

Also check that the models and migrations agree, which CI does not:

```console
hatch run python manage.py makemigrations --check --dry-run
```

## Tests

Every behavior change needs tests:

- Group the tests for a class or module in one `Test<Name>` class, with methods named
  `test_<method>_<scenario>`, in the same order as the source file.
- Write synchronous tests, and call async APIs through `asgiref.sync.async_to_sync`.
- Cover both the synchronous and the asynchronous variant of a paired API, such as
  `save_conversation` and `asave_conversation`.
- Mark tests that touch the database with `pytest.mark.django_db`.
- Cover the edge cases of each change, especially version conflicts, replayed
  operations, and the scoping of memory data to its `Directory`.

## Conventions

- Preserve strict typing and the existing type annotations; `src/` is checked with mypy
  and Pyrefly in strict mode.
- Follow the Ruff configuration, including the 120-character line limit.
- Keep synchronous and asynchronous variants of a paired API behaviorally equivalent.
- Use the Django ORM and its async methods (`aget`, `aupdate_or_create`, async iteration)
  instead of duplicating persistence logic. Wrap code that needs a transaction in a
  function decorated with `@sync_to_async` and `@transaction.atomic`, like
  `DjangoModelStore.write`.
- Use timezone-aware datetimes from `django.utils.timezone`.
- Models declare `verbose_name`, `help_text` and `db_comment` on every field, a
  `db_table_comment`, and a `Meta` that subclasses `TypedModelMeta`.
- Do not use `db_index=True` or `unique=True` on fields: declare uniqueness in
  `Meta.constraints`, named `%(app_label)s_%(class)s_<suffix>`, and add indexes to
  `Meta.indexes` only when a real query needs them. Set `db_index=False` on every
  `ForeignKey`.
- Generate migrations with the command below, using the sub-app's label; never
  hand-write or edit them, and never change a published migration.

  ```console
  hatch run python manage.py makemigrations memory -n "friendly_name"
  ```

## GitHub Actions

- Every action used in `.github/workflows/` (and local `action.yml` files) is pinned by
  `.github/workflows/actions.lock`, managed by the `gh actions-lock` extension.
- After editing a workflow or `action.yml`, run `gh actions-lock` and commit the lockfile in
  the same change. Never edit `actions.lock` by hand.
- Check with `gh actions-lock --verify` (read-only). If a tag moved upstream, investigate
  before running `gh actions-lock --relock`; never use `--accept-moved` without confirming
  why the commit disappeared.
- New workflows must declare minimal `permissions` and use `persist-credentials: false` on
  `actions/checkout`.

## Documentation

- Update `README.md` when a change affects documented behavior, public APIs,
  configuration, installation, or usage.
- Add user-visible changes to the `[Unreleased]` section of `CHANGELOG.md`.

## Pull requests

Keep them small and focused. Describe what changed and why, how it was tested, and any
breaking changes, migrations, or actions required from users.

## Issues

Include the django-pydantic-ai, Python, Django, Pydantic AI and Pydantic AI Harness
versions, the database backend, steps to reproduce, the expected and observed behavior,
and any traceback. Leave out tokens, credentials, and private data.
