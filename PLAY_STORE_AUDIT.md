# ASTRION V15.3.0 — Google Play readiness audit

**Product:** ASTRION  
**Project developer identified by the project owner:** Vertex Studios  
**Audit scope:** Public `ASTRION-WEB` repository and its V15.3.0 web/PWA files, based on the `v15.3-development` branch. This is not an audit of the separate private `ASTRION` project or an Android package.  
**Reviewed:** 2026-12-13

This repository contains a static PWA (`index.html`, `manifest.webmanifest`, `sw.js`, and icons). It has no Gradle project, Android `Manifest`, Capacitor configuration, APK/AAB, or Play Console account data. Consequently, items that require an Android binary or account cannot be certified from this repository. Do not treat this audit as a substitute for the Play Console declarations or final-binary review.

## Requirements

| Requirement | Classification | Evidence and action |
|---|---|---|
| Target API level | **CONDICIONAL** | No Android package or `targetSdkVersion` exists here, so no target API can be verified. If an Android app is submitted, set its target to the API level required by Google Play **at submission time** and verify it in the final AAB/Play Console. This is not an exemption from the requirement. |
| Android compatibility | **CONDICIONAL** | This repository is a browser-based PWA, not an Android binary. It uses browser storage, canvas, `fetch`, and a service worker. Test installation, standalone launch, navigation, offline behavior, supported Android/Chrome versions, and small-screen layouts on actual supported devices before any Android distribution claim. |
| Android manifest and permissions | **NO APLICA** | No Android manifest or native package is present in this web-only repository, so it declares no Android runtime permissions. The web manifest contains app metadata and icons, not Android permissions; the inspected web code does not request geolocation, camera, microphone, contacts, or notifications. If a separate Android wrapper is built, audit its merged manifest and every permission; this finding does not waive that review. |
| Privacy policy | **APLICA** | A standalone, bilingual `privacy.html` is included at the intended GitHub Pages path. It describes local storage, the PWA cache, optional NASA requests, external links, and hosting-provider limitations. The policy is **not yet publicly deployed from this branch**; verify the live HTTPS URL is accessible without sign-in and matches the final app before submission. |
| Data safety | **PENDIENTE DE VERIFICACIÓN** | The Play Console Data safety form applies to Play-distributed apps. The web code stores records locally and sends optional requests to NASA endpoints; requests also pass through hosting/network providers whose logs and practices are not established by this repository. Complete the form against the final Android binary, its complete SDK/dependency inventory, hosting, and provider practices. Do not infer “no data collected” solely from localStorage or this audit. |
| Content rating | **PENDIENTE DE VERIFICACIÓN** | A Play-distributed app must complete the content-rating questionnaire. The repository is educational astronomy content, but only the responsible developer can answer the current questionnaire for the final app and all included content. |
| Target audience and age groups | **PENDIENTE DE VERIFICACIÓN** | The Play Console audience declaration must reflect the intended users selected by the developer. The repository’s educational purpose does not establish that the app is intended for children. Decide the audience; if children are included, review and meet the applicable Families requirements and declarations before release. |
| Developer account and ownership | **PENDIENTE DE VERIFICACIÓN** | Account status, legal identity, contact details, payments profile, and Play Console ownership cannot be inspected here and were not changed. The project identifies Vertex Studios as developer; that does not verify the account holder or legal entity. Confirm all required account information directly in Play Console without inventing or changing ownership details. |
| Testing requirements | **PENDIENTE DE VERIFICACIÓN** | Test-track and production-access requirements depend on the Play Console account type, creation date, and current Google rules. Confirm the requirements shown for the actual developer account, complete the required testing track and tester participation if applicable, and retain evidence before requesting production access. |
| Android App Bundle and signing | **CONDICIONAL** | No Android artifact or signing configuration exists in this repository. If publishing an Android app, produce the required Android App Bundle, configure Play App Signing as required, protect upload credentials, and verify package ID, version code, signing, and install/update behavior. The PWA is not an AAB. |
| External SDKs | **NO APLICA** | No third-party SDK, package manifest, or native dependency is present in the inspected repository. The web app directly calls NASA endpoints with browser `fetch`; that is an external service connection, not an included SDK. Re-audit every dependency and SDK if a separate Android package is assembled, including SDK data-safety behavior. |
| Advertising and payments | **NO APLICA** | V15.3.0 in this repository has no advertising, donation, billing, or payment SDK/API or associated user flow. No advertising or payment functionality was added. This finding applies only to the reviewed web build; any future advertising or payment feature requires a fresh policy, SDK, Data safety, declaration, and applicable Play Billing review before release. |

## Observed web data flows

- `localStorage` holds records, projects, favorites/watch lists, telescope profiles, preferences, and learning progress. The service worker caches the same-origin app shell and static assets; it does not intercept requests to other origins.
- NASA APOD is requested from `science.nasa.gov`; NASA DONKI from `api.nasa.gov` with the public `DEMO_KEY` and a date range; image search from `images-api.nasa.gov`, with the search term in the request. APOD and image responses can provide HTTPS image URLs that the browser loads directly from the returned host, which may receive ordinary connection/request information.
- The UI links to NASA Exoplanet Archive/NASA science pages, JPL Horizons and Small-Body Database, and ESA Space Science. Following those links takes the user to the external provider.
- GitHub Pages is the configured static host. This repository cannot establish hosting/network logging, retention, or other provider-side processing.
- The checked-in web source includes no sign-in, analytics integration, ad SDK, payment SDK, or ASTRION-operated server endpoint. This statement does not cover a separately compiled Android app, external hosting logs, or future changes.

## Release gate

Before any Play submission, inspect the exact Android source and final artifact; confirm current Play target-API and testing rules in Play Console; publish and test the public privacy URL; complete Data safety, rating, audience, and account declarations truthfully; inspect merged manifest/SDK behavior; and verify the AAB, signing, and device compatibility. No release, account change, or merge to `main` is authorized by this audit.

## Google Play references

- [Target API level requirements](https://support.google.com/googleplay/android-developer/answer/11926878)
- [Data safety section](https://support.google.com/googleplay/android-developer/answer/10787469)
- [App content and content ratings](https://support.google.com/googleplay/android-developer/answer/9859655)
- [Target audience and app content](https://support.google.com/googleplay/android-developer/answer/9285070)
- [Testing requirements for personal developer accounts](https://support.google.com/googleplay/android-developer/answer/14151465)
- [Android App Bundles](https://support.google.com/googleplay/android-developer/answer/9859152)
- [Play App Signing](https://support.google.com/googleplay/android-developer/answer/9842756)
- [User Data and privacy policy requirements](https://support.google.com/googleplay/android-developer/answer/10144311)
