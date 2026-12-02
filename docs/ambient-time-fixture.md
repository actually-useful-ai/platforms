# Ambient Time fixture

The `platforms` suite can use an Ambient Time checkout as a read-only
acceptance fixture for non-Apple ports. I configure its location explicitly with
`AMBIENT_TIME_FIXTURE`, or pass a path to the `ambient_root` helper. There is no
default checkout location. Acceptance tests skip when the variable is unset or
the directory is absent.

## Contract

- Ship unit: `appstores/dist/www`
- Test pack ids: `tv-dial`, `tv-cosmic`, `tv-word-grid`, `clk-binary`
- Wearable sidecar: `appstores/pebble/golden-hour` (not in `www/`)
- Target list: root `platforms.yml`

## Commands

```sh
# In ambient-time: isolated pack build (does not touch dist/www)
node appstores/build/build.mjs --test-pack --pack
node appstores/build/smoke-test-pack.mjs
node appstores/build/smoke-test-pack.mjs --from-test-pack

# In platforms: set an absolute path to an existing checkout
export AMBIENT_TIME_FIXTURE=/path/to/ambient-time
PYTHONPATH=src:tools:. python3 -m platforms detect --project "$AMBIENT_TIME_FIXTURE" --json
PYTHONPATH=src:tools:. python3 -m platforms doctor --project "$AMBIENT_TIME_FIXTURE" --platform web-kiosk --json
PYTHONPATH=src:tools:. python3 -m unittest discover -s tests -p test_ambient_time_fixtures.py -v
```

The acceptance tests only read the checkout; they do not build its web bundle.
The full `www` manifest check skips if that bundle has not been built. Use
`unset AMBIENT_TIME_FIXTURE` to return to running without the external fixture.
