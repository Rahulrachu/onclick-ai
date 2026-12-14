# Code signing notes

OnClickAI.exe is currently unsigned, so Windows SmartScreen shows "Windows protected your PC" on first run (More info -> Run anyway). Signing removes the friction once the certificate builds reputation.

## Options
- Azure Trusted Signing (about $10/month): cheapest, works from GitHub Actions via `azure/trusted-signing-action`. Needs an Azure identity validation (individuals supported in some regions).
- OV/EV code-signing certificate (DigiCert, Sectigo, SSL.com): EV gives instant SmartScreen trust, OV builds it over time. Needs a hardware token or cloud HSM.
- SignPath Foundation: free for open-source projects only (repo is private today).

## CI wiring (when a certificate exists)
1. Store credentials as GitHub secrets (never in the repo).
2. After the PyInstaller step on windows-latest, sign both exes:
   `signtool sign /fd SHA256 /tr http://timestamp.digicert.com /td SHA256 dist\OnClickAI.exe`
3. Verify with `signtool verify /pa dist\OnClickAI.exe` before publishing to the `latest` release.
4. Always timestamp, so signatures stay valid after the certificate expires.
