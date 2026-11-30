# ACE Recovery Observer — submission materials

## Firebase provisioning status — 2026-12-01 (MYT)

Status observed during this task on 2026-12-01 (MYT). Hosting deployment and HTTP availability were checked; the Remote Config template was read back from Firebase. AI Logic provisioning and Firestore API/database setup remain blocked.

| Component | Current status | Evidence needed to advance |
| --- | --- | --- |
| Firebase project | Created: `ace-recovery-observer-pair`; current CLI login is `corwinlim@gmail.com` | Confirm the intended project in the active Firebase session |
| Registered Web App | Created; live AI runtime not verified | Verify its configuration matches this project without publishing private tokens |
| Firebase AI Logic initialization | **BLOCKED: `TOS_REQUIRED` still returned** | Successful initialization for this project and a genuine SDK inference result |
| Terms acceptance | Operator reports accepting the terms in `corwinlim@gmail.com`; Firebase initialization still returns `TOS_REQUIRED` | Establish why the backend still rejects provisioning for this account/project; the cause is not yet established |
| Firestore API | `firestore:databases:list` returns HTTP 403 because the API is disabled or not used | Successful API enablement in the intended project |
| Firestore database | Not created/completed | Database creation and rules deployment receipts |
| Firebase Hosting | Synthetic demo preview deployed at `https://ace-recovery-observer-pair.web.app` (HTTP 200); no live Firebase client configuration | Configure Firebase AI Logic and production App Check, then deploy a connected build |
| App Check / Authentication | Client integration is present; production provider and anonymous sign-in are not enabled or runtime-verified | Configure provider and anonymous auth; verify real tokens and auth behavior |
| Remote Config | Template deployed and read back as version 1 with `observer_cloud_model` | Verify fetch/activate from the connected web app after Firebase config is enabled |

The existing `.firebaserc` already sets `ace-recovery-observer-pair` as the default project. The hosted preview is built without Firebase client configuration, so its AI explanation is deterministic demo text. Source files, rules and templates are implementation artifacts, not proof of enabled services, deployed rules, successful inference or a submitted competition entry. Accepting terms in the UI does not by itself resolve a continuing `TOS_REQUIRED` response.

### Next verification steps

1. Confirm the active Firebase account, selected project and registered Web App refer to `ace-recovery-observer-pair`. Retain the exact initialization error and timestamp. Do not publish access tokens, service-account keys or App Check debug tokens.
2. Resolve `TOS_REQUIRED` through the official Firebase setup flow; if it persists, retain the error for support rather than assuming terms acceptance has propagated. This update does not identify the root cause.
3. Enable the Firestore API in the intended project, create the database and deploy/review the existing rules; verify each step separately.
4. Complete and verify App Check and Authentication configuration. Build and deploy a connected Hosting version; the current hosted version is only a demo preview without Firebase client configuration.
5. Capture actual SDK-reported inference source and behavior before claiming on-device, cloud or automatic fallback success. A successful Python synthetic test or deterministic demo explanation cannot substitute for Firebase runtime evidence.

**Gate:** GO for documentation and further setup investigation; HOLD for cloud runtime and deployment claims. Recovery authorization and clinical/production release remain **NO_GO**.

| Why Continue | Stop / Kill Criteria |
| --- | --- |
| Project and Web App have been created | Stop promotion if initialization still returns `TOS_REQUIRED` |
| Source, Remote Config template and demo Hosting deployment are available for verification | Do not present the demo deployment as a live Firebase AI Logic release |
| Synthetic demo can explain the intended workflow | Do not present deterministic demo text as live Firebase inference |


## Project description

ACE Recovery Observer is a Chrome web app for reviewing ambiguous workflow recovery states. It presents read-only synthetic evidence, explains the limits of each observation with Firebase AI Logic hybrid inference, and keeps every recovery decision with a human reviewer. Its value is a clear, low-friction way to understand uncertainty without turning a local status into false proof that an external action completed.

## How Firebase is used

The app imports and calls Firebase AI Logic from the web client. It prefers Chrome on-device inference through `InferenceMode.PREFER_ON_DEVICE` and falls back to a cloud model selected from an allowlisted Firebase Remote Config parameter. Firebase App Check protects AI Logic requests with limited-use tokens. Anonymous Firebase Authentication scopes optional synthetic audit writes to the current user; Firestore rules allow create-only records and deny reads, edits, and deletes. Remote Config controls the cloud fallback model.

## Features

- Five synthetic observation scenarios: pending without a local journal, ambiguous local action, observed local completion while authority is pending, inconsistent/quarantined state, and idle without recovery approval.
- A plain-language AI explanation with explicit uncertainty and a human-review boundary.
- An inference source label from Firebase AI Logic so reviewers can tell whether a request ran on-device or in the cloud.
- Copyable synthetic snapshot summary and optional create-only audit metadata.
- App Check, anonymous Authentication, Firestore, and Remote Config integration.
- Responsive Chrome-first interface with demo mode for offline walkthroughs.

## Existing project and submission-period work

This submission builds on the user-supplied ACE Recovery Observer v1 synthetic Python evidence package. Work added for this submission includes the Chrome web experience, Firebase AI Logic hybrid inference, App Check, Remote Config, anonymous Authentication, Firestore create-only audit storage and rules, Hosting configuration, submission documentation, and a license. The original frozen Python files remain bundled unchanged. The package was provided as a project artifact; prior public usage is not established by the supplied materials.

## Safety and limitations

This is a synthetic engineering prototype, not a clinical application. No real patient data is requested or stored. The web scenarios are fixed demo fixtures and are not connected to a live multi-database recovery authority. AI output explains the supplied synthetic evidence labels only; it cannot authorize a recovery, clear a hold, retry, replay, finish, or establish that an external action completed. Cross-database state is not an atomic snapshot. Independent human review must use a quiescent evidence copy.

## Project links

- Source repository: https://github.com/freshcanibowl/ace-recovery-observer
- Hosted web app: https://ace-recovery-observer-pair.web.app (synthetic preview; live Firebase AI Logic provisioning is pending)
- Public English demo video (3 minutes maximum): `ADD_PUBLIC_YOUTUBE_URL`
- Platform: Web (Chrome)
- License: Apache-2.0

## English demo-video outline (about 2 minutes)

1. **0:00–0:20 — Problem.** Introduce the tool as a synthetic, read-only observer for ambiguous workflow recovery states.
2. **0:20–0:50 — Observe.** Select “Intent · outcome unknown.” Show the journal, witness, classification, and `NO-GO` release gate.
3. **0:50–1:20 — Firebase AI Logic.** Click “Explain this state.” Show the on-device or cloud inference label returned by the SDK and read the short explanation. Keep App Check debug tokens out of the recording.
4. **1:20–1:40 — Guardrails.** Select the local-completion case and show that it still says recovery is not authorized.
5. **1:40–2:00 — Close.** Show the human-review note, synthetic-only boundary, Firestore create-only scope, and source repository link.

Capture real footage of the running app after Firebase AI Logic and App Check are provisioned. Demo-mode text is not live model output and should not be presented as Firebase inference.
