# MacroLog for Home Assistant

See your synced MacroLog diary on a Home Assistant dashboard. The integration checks the MacroLog API every five minutes and uses the time zone configured in Home Assistant.

## Install

You need Home Assistant 2026.12 or later, HACS, a signed-in MacroLog account with sync enabled, and MacroLog for Android (build 15 or later) or iOS (build 43 or later) to create a key.

1. [Add the custom repository in HACS](https://my.home-assistant.io/redirect/hacs_repository/?owner=MaxTheTurtle0&repository=ha-macrolog&category=integration). Alternatively, open HACS → ⋮ → Custom repositories, paste `https://github.com/MaxTheTurtle0/ha-macrolog` and choose **Integration**.
2. Download **MacroLog** in HACS and restart Home Assistant.
3. In MacroLog, open **Settings → Tracking → Home Assistant**. Leave **Allow logging water** off for read-only access. Select **Create and copy key**.
4. In Home Assistant, open [Settings → Devices & services → Add integration → MacroLog](https://my.home-assistant.io/redirect/config_flow_start/?domain=macrolog). Paste the key and submit. Keep the key private.
5. Open the MacroLog device to add entities to your dashboard. Each account needs its own key.

## What you get

| Sensors | Units |
| --- | --- |
| Calories consumed, calorie goal and remaining calories | kcal |
| Protein, carbohydrates and fat, each with a separate goal | g |
| Water and water goal | mL |
| Latest weight | kg |
| Logging streak | days |
| Last meal logged for today | timestamp |

Remaining calories can be negative. Goals stay unknown until there is a synced profile and weight. Today's meal time is unknown until food is logged. Offline changes appear after the phone syncs and Home Assistant refreshes.

With water logging enabled, two buttons add **250 mL** or **500 mL** to today's diary. For example, create an automation with a physical button as the trigger, select the **Button: Press** action, and target the MacroLog 250 mL button. Each press adds one drink. If a request times out, check your diary before pressing again.

## Privacy and access

A key grants access to the totals above and, optionally, water logging. The integration does not fetch individual food names or recipes. Home Assistant stores the key in its configuration. Protect your backups, dashboard access, history and any connected voice assistants. Revoking a key prevents future requests but does not erase previously recorded data.

MacroLog supports one active key per account. To disconnect, tap **Revoke** in MacroLog and remove the integration in Home Assistant. For a lost key or a permission change, revoke the old key, create a new one and use **Reconfigure** on the existing Home Assistant entry. Select the same account to preserve entity history.

## Development

Use Python 3.14 and install `homeassistant==2026.12.3 pytest pytest-asyncio`. Run `python -m pytest -q`. The tests use a local API fixture with Home Assistant Core. No MacroLog account is needed.

MIT licensed. This is a custom HACS repository.
