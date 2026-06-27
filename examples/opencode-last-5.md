# Example: Opencode Last 5 Messages By Project

```markdown
**ProjectAlpha**
Newest intent: actively tightening scheduler booking behavior.

- Updating default scheduler copy to avoid relative date labels.
- Carrying selected schedule mode into confirmed booking.
- Preserving configured online links instead of relying only on generated Google Meet links.
- Tightening customer-facing scheduler instructions.
- Exposing mode/link details in schedule tools.

Status: in-progress scheduler behavior update.
Next action: finish code changes, run build/lint, deploy and verify production.

**ProjectBeta**
Newest intent: finish verification and deploy/pre-prod proof after fixes.

- PHP syntax checks and diff checks are clean.
- Rerunning H5 production build after patches.
- Preparing pre-prod verification and screenshots.
- Using Docker for PHP checks because host PHP is missing.
- Earlier H5 build passed with expected warnings.

Status: verification phase.
Next action: complete build, deploy pre-prod, capture proof.

**ProjectGamma**
Newest intent: implement public + admin completeness after audit.

- User confirmed public + admin scope.
- Plan includes CMS footer links, real nav, site settings, search, comments, admin create/edit.
- Audit found visual-only search/comments and hardcoded copy.
- Audit found delete-then-insert reliability risk.
- Route coverage was being checked for exact implementation scope.

Status: plan/audit complete; implementation pending.
Next action: implement public and admin completeness pass.

**ProjectDelta**
Newest intent: completed and pushed.

- User requested push.
- Commit `abc1234` pushed to `origin/main`.
- Production was already deployed and verified.
- Stock bundle UI matches SKUs page grouping.
- Unrelated dirty files left untouched.

Status: done.
```

See `examples/management-brief.md` for the preferred multi-project management style with status and next action per project.
