# ACE Recovery Observer

**A read-only, synthetic recovery-state explainer built with Firebase AI Logic for Chrome.**

ACE Recovery Observer helps a reviewer understand the limits of evidence in an ambiguous workflow state. Select a synthetic scenario, inspect its local journal and witness summary, and ask Firebase AI Logic to explain the observed classification in plain language. It never authorizes recovery, clears a pending flag, retries, replays, or finishes an action.

## Firebase provisioning status — 2026-12-01 (MYT)

The following deployment status was reported by the project operator. This documentation update did not independently query Firebase or perform cloud provisioning.

| Component | Current status | Evidence needed to advance |
| --- | --- | --- |
| Firebase project | Created: `ace-recovery-observer-pair` | Confirm the intended project in the active Firebase session |
| Registered Web App | Created; live AI runtime not verified | Verify its configuration matches this project without publishing private tokens |
| Firebase AI Logic initialization | **BLOCKED: `TOS_REQUIRED` still returned** | Successful initialization for this project and a genuine SDK inference result |
| Terms acceptance | Operator reports accepting the terms in the signed-in account; the initialization error persists | Establish whether the backend recognizes acceptance for the intended account/project; the cause is not yet established |
| Firestore API | Not enabled | Successful API enablement in the intended project |
| Firestore database | Not created/completed | Database creation and rules deployment receipts |
| Firebase Hosting | Deployment not completed; no verified hosted release | Successful build, deployment receipt and an accessible deployed application |
| App Check / Authentication / Remote Config | Live configuration and operation not verified by this update | Service-specific configuration and runtime evidence |

The existing `.firebaserc` already sets `ace-recovery-observer-pair` as the default project. Source files, rules and templates are implementation artifacts, not proof of enabled services, deployed rules, successful inference or a submitted competition entry. Accepting terms in the UI does not by itself resolve a continuing `TOS_REQUIRED` response.

### Next verification steps

1. Confirm the active Firebase account, selected project and registered Web App refer to `ace-recovery-observer-pair`. Retain the exact initialization error and timestamp. Do not publish access tokens, service-account keys or App Check debug tokens.
2. Resolve `TOS_REQUIRED` through the official Firebase setup flow; if it persists, retain the error for support rather than assuming terms acceptance has propagated. This update does not identify the root cause.
3. Enable the Firestore API in the intended project, create the database and deploy/review the existing rules; verify each step separately.
4. Complete and verify the app's App Check and other required service configuration. Build the web app, deploy Hosting and verify the resulting URL. Hosting deployment must be assessed separately from AI Logic initialization.
5. Capture actual SDK-reported inference source and behavior before claiming on-device, cloud or automatic fallback success. A successful Python synthetic test or deterministic demo explanation cannot substitute for Firebase runtime evidence.

**Gate:** GO for documentation and further setup investigation; HOLD for cloud runtime and deployment claims. Recovery authorization and clinical/production release remain **NO_GO**.

| Why Continue | Stop / Kill Criteria |
| --- | --- |
| Project and Web App have been created | Stop promotion if initialization still returns `TOS_REQUIRED` |
| Source and deployment configuration are available for verification | Do not mark database, rules or Hosting as deployed without their receipts |
| Synthetic demo can explain the intended workflow | Do not present deterministic demo text as live Firebase inference |


## What changed in this build

This submission wraps the user-supplied ACE Recovery Observer v1 Python evidence package in a Chrome-first web experience. It adds Firebase AI Logic hybrid inference, App Check setup, Firebase Remote Config model labeling, anonymous Firebase Authentication, and an optional Firestore record for synthetic audit metadata. The frozen Python package remains in `ACE_Recovery_Observer_v1/` and its source is not changed by this web build.

## Features

- Five synthetic recovery-state scenarios with a fixed hold or observation classification.
- Firebase AI Logic using Chrome on-device inference when available, with cloud fallback through `InferenceMode.PREFER_ON_DEVICE`.
- App Check integration with a local debug-token mode; production must use an approved attestation provider.
- Optional anonymous sign-in and Firestore writes containing only a scenario classification, synthetic snapshot hash, and `NO_GO` release marker. Firestore rules deny reads, updates, and deletes.
- Remote Config for the displayed AI pathway label.
- No patient data input, no action replay, and no recovery authorization.

## Run locally

Requires Node.js 20 or newer.

```powershell
cd web
Copy-Item .env.example .env.local
# Fill in the Firebase web app values in .env.local
npm install
npm run dev
```

The interface runs without Firebase in demo mode. Demo explanations are deterministic text and do not make an AI call. To use live Firebase services, configure the Firebase values, App Check, AI Logic, Anonymous Authentication, Firestore, and Remote Config described below.

## Hosted preview

https://ace-recovery-observer-pair.web.app is the current synthetic demo build. It does not include Firebase client configuration, so the AI button shows a clearly labeled demo explanation. The live Firebase AI Logic path is present in source but is not active in this preview yet.

## Firebase setup

1. Create a Firebase project and register a Web app. Use the values from its web configuration in `web/.env.local`.
2. From the repository root, provision Firebase AI Logic:

   ```powershell
   npx -y firebase-tools@latest init ailogic
   ```

3. Enable Firebase AI Logic App Check enforcement. Register a reCAPTCHA Enterprise provider and put its site key in `VITE_FIREBASE_APPCHECK_SITE_KEY`.
4. For local development only, set `VITE_APPCHECK_DEBUG=true`. Load the app, copy the generated App Check debug token from the browser console, and register it in Firebase Console. Never commit a debug token or ship a debug build.
5. Enable Anonymous Authentication and create the default Firestore database. Publish the root `firestore.rules` rules.
6. Create a Remote Config string parameter named `observer_cloud_model` (default: `gemini-3.5-flash-lite`). The app accepts only the model IDs allowlisted in `web/src/firebase.js`. It displays the actual inference source returned by Firebase AI Logic.
7. Build and deploy Hosting:

   ```powershell
   cd web
   npm run build
   cd ..
   npx -y firebase-tools@latest deploy --only hosting,firestore:rules
   ```

For a public release, configure a production App Check attestation provider and turn off `VITE_APPCHECK_DEBUG`.

## Chrome on-device inference

Firebase AI Logic hybrid inference requires desktop Chrome 139 or newer and an available Chrome Prompt API model. On the first interaction, the browser may need to download that model. If on-device inference is unavailable, Firebase AI Logic can use the configured cloud model. Inference location is chosen by the SDK; the UI does not claim that a particular request ran locally.

## Safety boundary

This repository is a synthetic engineering prototype, not a clinical product. Its snapshots are not atomic across databases and do not prove external completion. The AI is instructed to explain labels only. Treat all outcomes as non-authoritative and preserve a quiescent evidence copy for independent human review. The source bundle's historical test receipts are not evidence that this new web build or Firebase setup has been tested or deployed.

## Build and verify the supplied Python prototype

Run the supplied recovery review exactly as its included `RECOVERY_README.md` describes:

```powershell
cd ACE_Recovery_Observer_v1
python .\run_recovery_review.py
```

That command reports the supplied observer's engineering gate separately from its unchanging `recovery_authorized=false` and `release_gate=NO_GO` boundaries.

## License

Apache-2.0. Third-party assets and Firebase dependencies retain their respective licenses.
