# ACE Recovery Observer — submission materials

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
- Hosted web app: Pending Firebase AI Logic and App Check provisioning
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
