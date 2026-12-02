# AI Missy deployment diagnosis — 2026-12-03 MYT

## Confirmed public deployment observation
Fetched HTTPS HTML and its referenced JavaScript directly. This was static inspection, not a browser interaction or inference test.

- URL: https://ai-missy-elderly-care-hybrid.web.app/
- HTML SHA-256: bb07cfef33ae04f983b8d30326c08833499a11a0eae1c55d15de8f7c626b1209
- Referenced script: /assets/index-CKRqX_SW.js
- Script bytes: 79799
- Script SHA-256: 633d3a73e4f77a40c90541cd754c5b496dce4e886390306aeb0677c17af40a9e
- Embedded production values for VITE_FIREBASE_API_KEY, VITE_FIREBASE_APP_ID, VITE_FIREBASE_PROJECT_ID and VITE_RECAPTCHA_ENTERPRISE_SITE_KEY are all empty strings.
- The configured guard therefore evaluates false and disables prepare/probe controls before making an AI request.

This establishes an immediate configuration blocker in the fetched bundle. It does not establish whether Firebase services are provisioned correctly. It is separate from the operator-reported ACE project TOS_REQUIRED error. Browser service workers may retain older resources; current static HTTP results do not establish every client's cached version.

The historical Build01 source has the same configuration guard and expected UI text, but exact deployed-source equivalence is NOT established.

## Added prevention
Run inside ai-missy-hybrid/:
```sh
npm ci
npm run check:ai-config
npm run build:ai
```

Fill .env.local locally using the intended AI Missy Web App configuration and production reCAPTCHA Enterprise site key. The check requires project ID ai-missy-elderly-care-hybrid and local debug off. It prints only SET/missing statuses. The existing npm run build remains usable for a manual-notebook-only build; build:ai adds the publishing preflight.

Checked: absent values -> exit 1; synthetic nonempty values with expected project -> exit 0. Synthetic success proves check behavior only. It cannot verify API key validity, App Check enrollment/enforcement, enabled services, terms acceptance, authorization, inference or clinical readiness.

## Next execution
1. Configure the correct Web App locally; keep debug tokens and credentials private.
2. Run build:ai; retain build identity and output hashes.
3. Review Hosting configuration for this subdirectory before deploying. Root firebase.json targets the separate ACE app and must not be used blindly.
4. After deployment, verify fresh HTML/assets, App Check and a genuine fixed-synthetic inference response.
5. Test device/cloud/fallback/offline separately and record SDK source. Do not edit or backdate the hackathon entry based on post-deadline repairs.

No deployment, Firebase provisioning or Devpost edit was performed. AI runtime remains NOT_VERIFIED; clinical release remains NO_GO.
