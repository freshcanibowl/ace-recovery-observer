# AI Missy Elderly Care Hybrid · Build 01

A daily care notebook and a reviewable caregiver handoff for older adults and their families. Record an everyday event, optionally add a next action, then select and copy the notes that belong in the next handoff.

## Run on Windows or macOS/Linux

Use Node.js 22.12+ (or 24 LTS). Extract the ZIP, open a terminal in the project directory, and run:

```sh
npm ci
npm run build
npm run preview
```

Open http://127.0.0.1:4173/ in Chrome. The notes and handoff work without Firebase settings. Use fictional examples. For offline reopening, load the production preview once online and allow the service worker to install. Browser storage is per origin and profile, accessible to other people using that profile, and may be cleared by the browser. The copied handoff is a plain-text draft that the user chooses where to paste. This prototype supports everyday coordination and contains no clinical decision workflow.

## Activate Firebase AI Logic

1. Register a Web app in a Firebase project. In AI Services → AI Logic, enable the Gemini Developer API and check that App Check enforcement is enabled.
2. Copy `.env.example` to `.env.local` and fill the three Firebase Web app identifiers. For local development, set `VITE_APPCHECK_LOCAL_DEBUG=true` and run `npm run dev`. Open the displayed localhost URL, click **Prepare on-device AI** or **Run hybrid demo**, then register the locally generated App Check debug token in the Firebase console. Keep that token private and reload. Use the same browser profile for later debug runs.
3. For a production build, register the HTTPS host with a reCAPTCHA Enterprise web key in App Check and set `VITE_RECAPTCHA_ENTERPRISE_SITE_KEY` before building. The debug flag is only honored in development. A static HTTPS host should serve the contents of `dist/` from the site root.
4. For local inference use compatible desktop Google Chrome. Check the current hardware, model and flags in the [Firebase Web setup guide](https://firebase.google.com/docs/ai-logic/hybrid/web/get-started). Use **Prepare on-device AI** to download or initialize the model from a user click. A valid cloud configuration cannot make unsupported hardware run the local model.

## Verify the two Firebase routes

| Evidence | Procedure |
| --- | --- |
| Local note suggestion | Enter a fictional note. Prepare the model, disconnect external internet, then click **Suggest a shorter note**. Confirm the UI reports `ON_DEVICE`. Review the suggestion before applying it. |
| Hybrid execution on-device | With the model ready in a compatible profile, run the **Hybrid inference** demo. Download its receipt when it shows `ON_DEVICE`. |
| Automatic fallback | With internet and App Check active, use a browser/profile where the local model is unavailable. Click the **same** Hybrid inference demo. Download its receipt when it shows `IN_CLOUD`. The app does not force cloud mode for this check. |
| Offline manual workflow | With the production preview previously loaded and the service worker active, go offline, reload, and save and preview a fictional note. |

The private note path uses `ONLY_ON_DEVICE`. The hybrid demo uses `PREFER_ON_DEVICE` with one constant synthetic prompt. It receives neither the form contents nor the selected handoff entries. Receipts use the SDK's response source; `UNREPORTED` does not count as proof. This starter build demonstrates cloud fallback through a fictional fixture. The actual caregiver handoff is assembled from human-entered notes, so every line can be reviewed against its source.

## Build 01 scope and evidence

New work for #BuildHybridAI: a standalone Web Chrome notebook, selectable handoff, offline shell, and Firebase AI Logic integration using `firebase/ai` with Firebase App Check. It uses the earlier AI Missy family coordination research as product background. It has its own code and storage and no operational dependency on the QVAC prototype, PAIR, or ACE Health OS.

`npm test` covers input validation, selected-only handoffs, and inference source attribution. Production bundling and three logic tests passed. Full browser interaction checks (saving, selection, clipboard, offline reload, deletion, and responsive layout) remain pending. The connected browser could not reach the local preview, and the environment blocked the local Chromium launch. Live Firebase/App Check, Gemini Nano and cloud fallback need the configured project and browser checks above. The source license is Apache-2.0. Public repository, hosted review URL, English demo video and submission are subsequent milestones.

| Why Continue | Stop / Kill Criteria |
| --- | --- |
| Family members can choose exactly what the next caregiver receives | Preview or clipboard includes an unselected note, or reveals a stale preview after selection changes |
| Local AI can reduce typing and retain the source facts | No verified `ON_DEVICE` result on a supported browser, or trial suggestions routinely add facts |
| A single Firebase SDK call can adapt to device availability | The same synthetic demo cannot produce both source receipts across compatible and unsupported environments |

[Competition rules](https://firebasehybridaihackathon.devpost.com/rules) · [Firebase hybrid configuration](https://firebase.google.com/docs/ai-logic/hybrid/web/configuration-options)
