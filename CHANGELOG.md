# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project uses [DjangoVer](https://www.b-list.org/weblog/2024/nov/18/djangover/) for release numbering.

## [Unreleased]

### Added
- A `django-pydantic-ai` Agent Skill, following the [Library Skills](https://library-skills.io/) project, bundled with the package for integrating and using the library in Django projects.
- A Django conversations app for persisting and reconstructing Pydantic AI `Conversation` objects by their conversation ID, with queryable usage counters.
- Django-backed persistent memory storage for Pydantic AI Harness, scoped by directory and supporting file reads, writes, deletes, path listing, and lexical search.
- Django models and an initial migration for memory directories, stored files, and idempotent operation receipts. Write versions use SHA-256 content hashes, while delete mutations return `None` as their version.

### Fixed
- The missing `memory` migration that makes `Receipt.version` non-nullable, storing an empty string for deletes as the model already did. Run `migrate` after upgrading.
