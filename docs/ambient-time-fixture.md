# Ambient Time fixture

The `platforms` suite treats `~/workspace/ambient-time` as a read-only
acceptance fixture for non-Apple ports.

## Contract

- Ship unit: `appstores/dist/www`
- Test pack ids: `tv-dial`, `tv-cosmic`, `tv-word-grid`, `clk-cistercian`
- Wearable sidecar: `appstores/pebble/golden-hour` (not in `www/`)
- Target list: root `platforms.yml`

## Commands

```sh
# In ambient-time — isolated pack build (does not touch dist/www)
node appstores/build/build.mjs --test-pack --pack
node appstores/build/smoke-test-pack.mjs
node appstores/build/smoke-test-pack.mjs --from-test-pack

# In platforms — detect / doctor against the fixture
PYTHONPATH=src:tools:. python3 -m platforms detect --project ~/workspace/ambient-time --json
PYTHONPATH=src:tools:. python3 -m platforms doctor --project ~/workspace/ambient-time --platform web-kiosk --json
```

The checks read existing files and leave the fixture unchanged.
