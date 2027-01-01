# Android and iOS release
This package provides a Capacitor build project, not signed binaries. Deploy the backend publicly over HTTPS first. Change com.example.fitledger to your unique reverse-domain application ID before adding platforms. Install Node 22+, Android Studio and its supported JDK; for iOS use macOS and compatible Xcode. Confirm current store SDK requirements before submission.

From mobile/: `npm install`. Set API_BASE to the HTTPS backend URL (PowerShell: `$env:API_BASE="https://your-domain.example"`; Bash: `export API_BASE=https://your-domain.example`). Run `npm run prepare:web`, `npx cap add android`, `npx cap add ios` (iOS on Mac), then `npm run sync`. Open with `npx cap open android` or `npx cap open ios`. Re-run sync after changes.

Android: configure app icon, version, signing key and release build in Android Studio; generate a signed Android App Bundle (AAB). Create a Play Console listing, complete data safety, health declarations where applicable, testing and review requirements. Upload the AAB.

iOS: set signing team, bundle ID, icons and version in Xcode. Test on device, archive and distribute through App Store Connect. Complete privacy disclosures, review notes, screenshots and account deletion verification. Apple developer membership and signing credentials are required.

Both: publish a privacy policy and support contact; verify HTTPS, login, deletion, export, accessibility, safe-area layout and network failures. Store review may require additional native functionality or policy changes. No store submissions have been performed.
