# HungLauncherCore

A desktop Minecraft launcher prototype with UI support for:

- Vanilla install profiles
- Forge install profiles
- Fabric install profiles
- NeoForge install profiles
- Microsoft login through Auth0 (device flow)
- Offline profile creation gated behind Microsoft sign-in

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt pytest
python app.py
```

## Auth0 + Microsoft setup

Set environment variables before launching:

```bash
export AUTH0_DOMAIN="your-tenant.us.auth0.com"
export AUTH0_CLIENT_ID="your-native-app-client-id"
# optional
export AUTH0_AUDIENCE="https://your-api-audience"
```

In Auth0:

1. Create a Native Application.
2. Enable **Device Code** grant.
3. Add Microsoft social connection and enable it for this app.
4. Ensure scopes include `openid profile offline_access`.

## Notes

- Installer writes a profile manifest and is structured for later integration with real installer binaries.
- Version selectors pull live metadata from Mojang, Fabric, Forge, and NeoForge endpoints.
- Offline account creation is blocked unless at least one Microsoft account already exists.
