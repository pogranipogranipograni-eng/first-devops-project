# 0001. Blog schema and Flyway

## Status

Accepted

## Context

Homework: a blog database in 3NF (users, articles, categories, comments, tags, many-to-many).
Schema should be repeatable, not applied by hand on each machine.
We also looked at Liquibase.

## Decision

Use **Flyway** (Community). One versioned SQL file, then `migrate`.
Liquibase is stronger (rollback in the free edition, more formats) and heavier. We do not need that here.

We use a migration tool so the schema has a version, the same SQL runs everywhere, and we do not rely on memory or paste into `psql`.

English names, `snake_case`, plural tables. Not `user` (reserved in PostgreSQL).

## Schema

### `users`

| Column | Type | Notes |
|---|---|---|
| `id` | bigserial | PK |
| `login` | text | unique, not null |
| `email` | text | unique, not null |
| `display_name` | text | not null |
| `password_hash` | text | not null |
| `created_at` | timestamptz | default now() |

### `categories`

| Column | Type | Notes |
|---|---|---|
| `id` | bigserial | PK |
| `name` | text | unique, not null |
| `slug` | text | unique, not null |
| `description` | text | optional |

### `articles`

| Column | Type | Notes |
|---|---|---|
| `id` | bigserial | PK |
| `author_id` | bigint | FK → `users.id`, ON DELETE RESTRICT |
| `category_id` | bigint | FK → `categories.id`, ON DELETE RESTRICT |
| `title` | text | not null |
| `slug` | text | unique, not null |
| `body` | text | not null |
| `published_at` | timestamptz | null = draft |
| `created_at` | timestamptz | default now() |

Author of a post is a row in `users`, not a separate table.

### `comments`

| Column | Type | Notes |
|---|---|---|
| `id` | bigserial | PK |
| `article_id` | bigint | FK → `articles.id`, ON DELETE CASCADE |
| `author_id` | bigint | FK → `users.id`, ON DELETE RESTRICT |
| `body` | text | not null |
| `created_at` | timestamptz | default now() |

### `tags`

| Column | Type | Notes |
|---|---|---|
| `id` | bigserial | PK |
| `name` | text | unique, not null |
| `slug` | text | unique, not null |

### `article_tags`

Join table. Article–tag is M:N. Without this table we would store a list in one cell (breaks 1NF) or copy the article once per tag.

| Column | Type | Notes |
|---|---|---|
| `article_id` | bigint | FK → `articles.id`, ON DELETE CASCADE |
| `tag_id` | bigint | FK → `tags.id`, ON DELETE RESTRICT |
| `added_at` | timestamptz | default now(); belongs to the link, not to article or tag |

PK: `(article_id, tag_id)`

## Flyway

Put SQL in `db/migration/`. First file: `V1__create_blog_schema.sql`.
`V` = run once. `R` = run again only when the file changes. We start with `V` only.

## Consequences

- Empty database + Flyway → same six tables.
- No `undo` in Flyway Community; a mistake is a new `V2__…` (fix forward) or restore.
- `\d` on each table must show the foreign keys above.
