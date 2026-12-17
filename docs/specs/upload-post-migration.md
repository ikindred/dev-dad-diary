# Spec: move publishing from Buffer to Upload-Post (and automate YouTube)

Status: ready to build · Owner: Kindred · Repo: ikindred/dev-dad-diary · Drafted 2026-12-15

## Why
Today `publish.py` posts to Facebook, Instagram and TikTok through Buffer, and YouTube is uploaded by hand.
Upload-Post posts to all four with one API, so YouTube Shorts gets automated as well.
**Update 2026-12-17:** Kindred is on the Upload-Post **Basic plan**. Profile `default` has TikTok + Instagram
(devdaddiaryph), YouTube (Dev Dad Diary) and the Facebook page Dev Dad Diary connected. It still ships behind a
per-network switch, so the cut-over is a config change that can be rolled back.

## Goal
1. A publisher layer in `publish.py` that sends each network to `buffer` or `upload-post`, chosen by config.
2. YouTube becomes a fourth automated network (Upload-Post only).
3. Nothing else about the flow changes: Telegram approve/hold, recommended slots, `published.json` / `state/schedule.json`,
   the Supabase bucket, the 3-day cleanup, and "a network that already has a post is skipped".
4. Once he subscribes, switching over is a config change. Removing Buffer is a separate PR that comes later.

## Non-goals
- No changes to build.py rendering, poll.py commands, AUTOMATION.md topic flow or the hold window.
- No Upload-Post MCP or SDK. Use stdlib `urllib` through the existing `http()` helper, the same way Buffer is called.

## Config
| Name | Where | Default | Meaning |
|---|---|---|---|
| `PUBLISH_ROUTES` | repo variable + .env | `facebook=buffer,instagram=buffer,tiktok=buffer` | network=publisher, comma-separated. A network left out is not posted. |
| `UPLOAD_POST_API_KEY` | secret + .env | — | Required only if any route says `upload-post` |
| `UPLOAD_POST_USER` | repo variable + .env | `default` | The Upload-Post profile name (`user` field) |
| `FACEBOOK_PAGE_ID` | repo variable (optional) | — | Sent as `facebook_page_id` when set |
| `YOUTUBE_PRIVACY` | repo variable (optional) | `public` | Set to `private` or `unlisted` for test runs |

Validate on startup. A malformed route, an unknown network or publisher, `youtube=buffer`, or upload-post without
a key or user should fail before anything is uploaded, with one clear Telegram line.
Add the new names to `.env.example`, `publish.yml` env, and the README secrets line.

## Upload-Post API (from docs.upload-post.com/api/upload-video.md)
- `POST https://api.upload-post.com/api/upload`, header `Authorization: Apikey <key>`, multipart form-data.
  **Corrected 2026-12-17:** the docs also accept `Content-Type: application/json` with the same field names when
  `video` is a URL (`platform` as a JSON array). We send JSON: no multipart encoder needed.
- `video` = the **public Supabase URL** (URLs are allowed), so the existing bucket upload is reused.
- Core fields: `user`, `platform[]`, `title`, `description`, `scheduled_date` (ISO-8601 with offset; send UTC `Z`),
  `async_upload`, `first_comment`, `external_id`.
  **Corrected 2026-12-17:** `external_id` is a label only ("reusing one never blocks a publish"); it is echoed in
  status and history. The dedupe guard is an `Idempotency-Key` header (24-hour window), not `external_id`.
  `title` is required for YouTube (`youtube_title` falls back to it), so YouTube requests send both.
- Per platform:
  - **TikTok**: `title` = post text, `privacy_level=PUBLIC_TO_EVERYONE`, `post_mode=DIRECT_POST`, `is_aigc` (see Open decisions).
  - **Instagram**: `media_type=REELS`, `share_to_feed=true`, `title` = post text.
  - **Facebook**: `facebook_media_type=REELS`, `facebook_description` = post text, `facebook_page_id` if set.
  - **YouTube**: `youtube_title` / `youtube_description` from `posts.youtube(ep)`, `privacyStatus` = `YOUTUBE_PRIVACY`,
    `selfDeclaredMadeForKids=false` (parent audience, not kids), `containsSyntheticMedia` (see Open decisions),
    `thumbnail_url` = the bucket URL of `epNN-thumbnail.jpg` when the build artifact has one (upload it next to the mp4).
- Responses: scheduled is **202** `{success, job_id, scheduled_date}`. Async is 200 `{success, request_id, ...}`; poll
  `GET /api/uploadposts/status?request_id=…` with the same backoff as `ASSET_POLL_SECONDS`. Immediate is 200
  `{success, results{platform:{success,url|error}}}`.
  **Corrected 2026-12-17 (docs.upload-post.com/api/upload-status):** the status reply is
  `{request_id|job_id, external_id, status, completed, total, results[], last_update}` where `results` is an **array**
  of `{platform, success, message, upload_timestamp}`. Top-level `status`: `pending`, `queued`, `processing`,
  `in_progress`, `completed`, `failed`, `retryable` (404 `not_found`). Stop on `completed`/`failed`; a `completed`
  job can still carry `success: false` for a platform. Scheduled jobs can be polled with `?job_id=`.
  Errors: 400/401/403/404 `{success: false, message}`, 429 quota (with `usage`), 500 `{success: false, error}`.
- **Confirmed 2026-12-17 against docs.upload-post.com (upload-video, upload-status, schedule-posts):**
  - Enums as above: TikTok `privacy_level=PUBLIC_TO_EVERYONE`, `post_mode=DIRECT_POST`, `is_aigc` (bool, default
    false); Instagram `media_type=REELS`, `share_to_feed` (default true); Facebook `facebook_media_type=REELS`,
    `facebook_description`, `facebook_page_id`; YouTube `privacyStatus` (`public|unlisted|private`),
    `selfDeclaredMadeForKids`, `containsSyntheticMedia`, `thumbnail_url` (public URL allowed).
  - Cancel a scheduled job: `DELETE /api/uploadposts/schedule/<job_id>` (refunds the reserved credits; 404 if gone).
    Edit: `PATCH` on the same path. Not used by this PR.
  - When a scheduled job reads `video`: **not stated**. schedule-posts says the media "is never uploaded again"; the
    3-day retention after the last post covers either case, so nothing changes.
  - Plans: TikTok is refused on the Free plan (403); Basic is fine. Scheduling reserves one upload credit per
    platform. The OpenAPI component schemas were not read (6 MB file); enums come from the upload-video page.

## Design
- **One request per network**, not one multi-platform request: every network has its own slot (schedule.json) and its
  own text, and per-network state keeps reruns idempotent. Set `external_id = f"{ep}-{service}"` as a label for
  tracing (it does not dedupe; see Corrected above). `published.json` stays the double-post guard, as with Buffer.
  Scheduled requests also send `Idempotency-Key: {ep}-{service}-{scheduled_date}`, so a request retried after a timeout
  or a crash before `published.json` is saved replays the first job. "Now" requests send none: a replayed failed job
  would block a retry for 24 hours.
- `when == "now"` → no `scheduled_date`, `async_upload=true`, then poll the status. `dueAt` = now.
  **Added 2026-12-17:** a status call that errors is retried, and a job still unfinished after the last poll is
  recorded with `"status": "processing"` (summary: `(upload-post, still processing)`) instead of failing: it was
  accepted, so a rerun must not post it twice. Only a `failed` job (or a platform `success: false`) is a failure.
- Otherwise → `scheduled_date` = the slot in UTC. Store `{"id": job_id, "dueAt": ..., "via": "upload-post"}`.
  Buffer posts get `"via": "buffer"`, and old entries without `via` count as buffer.
- ~~Split `publish.py` into `publishers/buffer.py` and `publishers/upload_post.py`.~~ **Changed 2026-12-17:** both stay
  in `publish.py` as separate sections. The tests patch `publish.http` and `publish.time.sleep`; a split would rewrite
  every Buffer test for code that step 4 deletes anyway (deleting the Buffer section is the same one-PR job). Each
  network is posted through one `post_to(service, when)` that dispatches on the route. Buffer's org/channel/asset
  lookups run once per episode, and only when at least one pending network routes to Buffer.
- `SERVICES` comes from the routes, not a constant. Add `youtube` to `schedule.PLATFORMS`, give `schedule.json` a
  `"youtube": "18:00"` slot (Kindred can change it), and make `load_rules` require only the slots for routed networks
  (`load_rules(platforms=...)`; callers that don't pass it — poll, autopost, preview — require the three default ones).
- `posts.py`: YouTube is still `title`/`description` (no `text`). Update the docstring, which currently says
  "posted by hand".
- The summary drops "YouTube stays manual." when YouTube is routed, and each Upload-Post line names the publisher,
  e.g. `youtube: Tue 6:00 PM (upload-post)`. **Changed 2026-12-17:** Buffer lines stay as they are (no `(buffer)`),
  so the existing summary tests pass unchanged.
- Upload-Post errors go through `http()`, which never logs keys. Report free-plan refusals (such as TikTok on the
  free plan) as that network's failure, never a crash.
- Same changes to the docs: README pipeline diagram and commands table ("now" no longer says Buffer `shareNow`),
  the AUTOMATION.md line 5 "YouTube stays manual", and the build.py comment that mentions Buffer.

## Tests (`tests/test_publish.py`, plus `tests/test_schedule.py` / `tests/test_posts.py` where touched)
Keep every existing Buffer test passing under the default routes. Add tests for:
- route parsing and validation errors, and no key needed when nothing routes to upload-post
- each network's form fields (REELS types, YouTube made-for-kids false, privacy from `YOUTUBE_PRIVACY`, thumbnail_url)
- scheduled 202 → job_id stored; "now" → async + status polling → done; status failed → network failure
- a mixed route (fb/ig/tt=buffer, youtube=upload-post) creates 3 Buffer posts + 1 Upload-Post job
- a rerun skips networks already in `published.json`, including after the routes change (no double post on switch-over)
- the summary has no "YouTube stays manual" when YouTube is routed

## Rollout
1. **Build:** merge with the default routes (all Buffer), so nothing changes in production yet. Set the
   `UPLOAD_POST_API_KEY` secret and `UPLOAD_POST_USER=default`.
2. **Smoke test** locally on one already-published episode, YouTube only, private:
   `PUBLISH_ROUTES=youtube=upload-post YOUTUBE_PRIVACY=private python3 publish.py epNN --when now`
   Check that the Short shows up in YouTube Studio and the summary line reads `(upload-post)`.
3. **Cut over:** set `PUBLISH_ROUTES=facebook=upload-post,instagram=upload-post,tiktok=upload-post,youtube=upload-post`
   and watch two days of auto-posts. Rollback = set it back to the Buffer routes.
4. **Then:** a separate PR deletes `publishers/buffer.py`, the Buffer secrets and variables, and the Buffer tests.
   Cancel Buffer.

## Open decisions (Kindred)
- TikTok `is_aigc` and YouTube `containsSyntheticMedia` for AI-voiced doodle animation: default both to **false** behind
  env flags (`TIKTOK_AIGC`, `YOUTUBE_SYNTHETIC`) until he decides.
- YouTube slot time (default 18:00 Manila).
