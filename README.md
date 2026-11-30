# ACE Recovery Observer

**A read-only, synthetic recovery-state explainer built with Firebase AI Logic for Chrome.**

ACE Recovery Observer helps a reviewer understand the limits of evidence in an ambiguous workflow state. Select a synthetic scenario, inspect its local journal and witness summary, and ask Firebase AI Logic to explain the observed classification in plain language. It never authorizes recovery, clears a pending flag, retries, replays, or finishes an action.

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
