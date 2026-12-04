# Offline guide

The service worker downloads all local pages, scripts, styles, fonts and referenced photos for the currently opened language after an online visit. The localized progress indicator confirms readiness only after every resource is cached. Each device/browser must complete its own download. The approximately 40 MB download runs automatically; later versions reuse resources whose content hashes have not changed. Incomplete updates retain the previous complete copy.

External websites, Maps, WhatsApp and bookings require connectivity. API calls are never cached/replayed, particularly manual paid traffic consultations. Saved local forecast/football/currency resources retain their recorded dates; the offline indicator warns that data is saved. Browser storage can be cleared or evicted, so offline availability depends on the retained download. Normal tabs work; installing via Add to Home Screen is optional.

Run `python scripts/build-offline.py` after content generation; both page generators call it automatically. A content hash versions each language cache. Test with `python tests/verify_offline_guide.py` against a local server on port 8766, or pass a deployed origin.
