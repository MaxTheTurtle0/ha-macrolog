"""Load the custom integration into Home Assistant with a local API fixture."""

from pathlib import Path
from unittest.mock import patch

import pytest
from aiohttp import web
from homeassistant import bootstrap, config_entries, core, loader
from homeassistant.const import CONF_API_KEY

from custom_components.macrolog import api


@pytest.mark.asyncio
@pytest.mark.parametrize("allow_water", [True, False])
async def test_setup_and_water(tmp_path, allow_water):
    key = "mlha_" + "a" * 43
    drinks = []

    async def serve(request):
        assert request.query["timeZone"] == "Europe/Berlin"
        if request.headers.get("Authorization") != "Bearer " + key:
            return web.json_response({}, status=401)
        if request.method == "POST":
            drinks.append(await request.json())
        return web.json_response(
            {
                "accountId": "test",
                "allowWater": allow_water,
                "values": {
                    "water": sum(d["amountMl"] for d in drinks),
                    "calories": 320,
                    "last_meal": "2026-01-01T10:00:00Z",
                },
            }
        )

    app = web.Application()
    app.router.add_route("*", "/summary", serve)
    server = web.AppRunner(app)
    await server.setup()
    site = web.TCPSite(server, "127.0.0.1", 0)
    await site.start()
    (tmp_path / "custom_components").symlink_to(
        Path(__file__).resolve().parents[1] / "custom_components"
    )
    hass = core.HomeAssistant(str(tmp_path))
    loader.async_setup(hass)
    hass.config.skip_pip = True
    hass.config_entries = config_entries.ConfigEntries(hass, {})
    try:
        await bootstrap.async_load_base_functionality(hass)
        assert await bootstrap.async_setup_component(hass, "network", {})
        await hass.config.async_set_time_zone("Europe/Berlin")
        with patch.object(
            api, "URL", f"http://127.0.0.1:{server.addresses[0][1]}/summary"
        ):
            flow = hass.config_entries.flow
            form = await flow.async_init("macrolog", context={"source": "user"})
            assert form["type"] == "form"
            error = await flow.async_configure(
                form["flow_id"], {CONF_API_KEY: "mlha_" + "b" * 43}
            )
            assert error["errors"] == {"base": "invalid_auth"}
            result = await flow.async_configure(form["flow_id"], {CONF_API_KEY: key})
            assert result["type"] == "create_entry"
            await hass.async_block_till_done()
            sensors = hass.states.async_all("sensor")
            buttons = hass.states.async_all("button")
            assert len(sensors) == 14
            assert len(buttons) == (2 if allow_water else 0)
            assert any(s.state == "320" for s in sensors)
            if allow_water:
                button = next(b for b in buttons if "250" in b.entity_id)
                await hass.services.async_call(
                    "button", "press", {"entity_id": button.entity_id}, blocking=True
                )
                assert len(drinks) == 1 and drinks[0]["amountMl"] == 250
                assert any(s.state == "250" for s in hass.states.async_all("sensor"))
            assert await hass.config_entries.async_unload(result["result"].entry_id)
    finally:
        await hass.async_stop(force=True)
        await server.cleanup()
