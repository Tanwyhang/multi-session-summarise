# Example: Multi-Project Management Brief

This example uses fictional project names and placeholder URLs. It demonstrates the preferred summary style: newest intent first, then concise evidence bullets, status, and next action.

```markdown
ProjectAtlas
Newest intent: finish admin proof path; current blocker is admin route/proxy behavior on pre-prod.
- Admin login works.
- Admin menu routes are generated as `/dashboard/...`.
- Pre-prod proxy currently forwards `/admin/`, `/api/`, `/media/`, and `/assets/`, but not `/dashboard/...`.
- Agent is testing `/dashboard/...` directly through the backend container to decide if this is a deployment config gap or just an external URL shape issue.
- Broader goal remains proof-complete visual/data parity before production cutover.
- Production/DNS/SSL cutover remains paused until final visual/admin QA passes.
Status: verification blocked/being diagnosed on admin route proxying.
Next action: determine whether the proxy needs `/dashboard/` support or whether admin URLs should be adjusted before capturing final admin screenshots.

ProjectBeacon
Newest intent: embedded walkthrough scroll-lock bug is fixed, pushed, deployed, and verified.
- Locked user-driven scroll inside the walkthrough iframe.
- Blocks mouse wheel, touch scroll, and keyboard scroll keys inside `/guide/embed`.
- Hides iframe scrollbars.
- Keeps guide-controlled `scrollIntoView()` working for the fake cursor/tutorial steps.
- `npm run lint` passed.
- `npm run build` passed.
- Commit pushed: `abc1234 Lock walkthrough iframe scrolling`.
- Production deployment ready: `https://project-beacon-preview.example.com`.
- Main URL updated: `https://project-beacon.example.com`.
Status: done and deployed.
Next action: user QA of walkthrough behavior if needed.

ProjectCanopy
Newest intent: final public/admin/CMS/storage pass is implemented and verified.
- Added full Storage CRUD: upload, list, copy/open URL, delete Storage object, cleanup media index records.
- Uploads now index into the media library; admin can create/edit/delete media records.
- Remaining public labels are CMS-editable: profile labels, badges, stats labels, blog/landing nav labels, ID/age suffix labels.
- Risky bulk delete/insert was replaced with transactional RPCs.
- Admin caps removed on pages/comments.
- Added easier page/blog block editing: hero, markdown, feature grid, CTA, FAQ, with advanced JSON still available.
- Added public comment spam guards: honeypot and 10-minute duplicate throttle.
- Added media cleanup for owned storage objects on relevant deletes.
- Database migration applied: `005_final_cms_completion.sql`.
- Final lint/build passed.
- Final remote counts are clean; no smoke data/storage objects remain.
Status: done, verified, and clean according to latest messages.
Next action: optional final user/admin walkthrough before production launch.
```
