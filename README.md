# Chicago Free Meal Finder

A static PWA modeled after Chicago Library Workspaces. No API key, backend, or account required.

## GitHub Pages
Create a **new public repository** named `chicago-free-meal-finder` (do not overwrite the library repo). Upload all files in this folder to its root. In Settings → Pages select Deploy from a branch → main → /(root), Save. Open the published HTTPS URL in Safari, tap Share → Add to Home Screen. Load once online to cache the app. Transit and external sources require internet.

## Data and maintenance
The starter directory has 28 program listings, reviewed online 2026-12-06. Provider and Food Depository sources are distinguished from county/other directory listings and historical/manual entries. Not real-time. Call first where indicated. Local edits and favorites are stored on the current device; export backups. The separate meals.json is a maintenance reference; the app uses embedded BASE data so standalone HTML works. To publish a shared data update, edit meals.json and replace the BASE array in index.html, and increment the service worker cache version. Do not embed personal information in a public repository.

Local test: python3 -m http.server 8000. The PWA requires HTTPS for service workers outside localhost.

Francis House schedule updated from user-supplied posted hours: Monday 5–9 PM (dinner 7 PM), Saturday 11 AM–3 PM (lunch 12:30 PM). Access and meal duration are not confirmed.
