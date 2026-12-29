# Wikipedia scraping benchmark: hosted Lightpanda + Kasaro

## Introduction

This benchmark measures real-world Wikipedia scraping bandwidth and cost using hosted Lightpanda over the Chrome DevTools Protocol (CDP) and Kasaro residential proxies.

`benchmark.py` runs a sequential, cold-cache benchmark over **100 Wikipedia URLs**, recording every HTTP request/hop observed through CDP - including redirects and failed requests. Each page gets a fresh browser context with cache disabled, and the run reports per-request upload/download bytes, duration, status, resource type, cache/failure flags, plus totals and a Kasaro cost estimate at `$0.30/GB`.

## What it produces

Each run creates a timestamped directory under `reports/`:

- `run.log`  -  console mirror with configuration, every HTTP request, page results, and final totals.
- `requests.jsonl`  -  one machine-readable JSON object per HTTP request/hop.
- `requests.csv`  -  flattened per-request bandwidth and timing table.
- `report.json`  -  complete run metadata, page results, nested request records, totals, and cost.
- `summary.json`  -  compact totals and Kasaro cost summary.
- `summary.md`  -  human-readable report with a 100-row page table.
- `extracted/`  -  optional article text when `--save-content` is supplied.

For every request, the report includes upload bytes, download bytes, total bytes, estimated cost, duration, status, resource type, cache/failure flags, and the byte-measurement basis. The final summary includes total upload/download bytes, total elapsed/page/request time, and Kasaro cost.

## Article Assessment

The linked DEV Community article is a useful architecture overview, but its 75/150/300 KB scenarios are explicitly illustrative planning assumptions - not measured Wikipedia traffic. Its $0.30/GB formula is useful, while a “typical” 155 KB article must not be treated as a benchmark result. This runner replaces those assumptions with per-request CDP observations and provides a later reconciliation path against Kasaro's actual usage counters.

Article: https://dev.to/ranjancse/wikipedia-scraping-bandwidth-and-pricing-with-lightpanda-kasaro-residential-proxies-41ai

## 1. Install

Python 3.10+ is recommended.

```bash
cd wikipedia_lightpanda_benchmark
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env            # Windows: copy .env.example .env
```

No local browser download is needed because this script connects to hosted Lightpanda over CDP.

## 2. Lightpanda

1. Replace the below Lightpanda CDP WS URL with the hosted one. Here is an example on how to set the CDP WS URL.

```bash
export LIGHTPANDA_CDP_WS_URL='wss://uswest.cloud.lightpanda.io/ws'
```

## 3. Validate and run

The included `urls.txt` has 100 sample English Wikipedia articles. Replace it with your own list, one absolute Wikipedia HTTP(S) URL per line; blank lines and lines beginning with `#` are ignored.

```bash
python benchmark.py --validate-only
python benchmark.py --save-content
```

Useful options:

```bash
# Faster smoke test with a custom list (not the full 100-page benchmark)
python benchmark.py --urls-file smoke_urls.txt --allow-other-count

# Full page load (default): documents and subresources
python benchmark.py --resource-mode full

# Lightpanda text-oriented loading: skip images, media, iframes, workers, etc.
python benchmark.py --resource-mode text

# Custom timeouts/pacing and price override
python benchmark.py --timeout-ms 60000 --idle-timeout-ms 8000 --delay-seconds 2 \
  --price-usd-per-gb 0.30
```

Sequential execution is intentional: it makes per-page attribution straightforward and avoids uncontrolled proxy rotation/concurrency. Each page gets a fresh browser context and requests cache disabling. A failed page is recorded and the run continues.

Lightpanda Cloud closes a CDP connection after 15 minutes. The runner therefore recycles connections before that limit - by default after **10 pages or 300 seconds**, whichever comes first - and reconnects with retries. Use `--session-max-pages` and `--session-max-seconds` to tune this; the time limit must remain below 900 seconds. The report records `cdp_connections`, and total elapsed time includes reconnect overhead while per-page timings exclude it. If you need one consistent exit IP across the whole run, configure a Kasaro sticky session; a rotating `v1_rotate` username can select a new exit when a connection is recycled.

## 4. Understand the byte measurements

CDP can observe browser request/response events, but it cannot see all bytes on the upstream proxy connection:

- **Upload bytes** are estimates from the HTTP request line, available headers, and POST data. HTTP/2 HPACK framing, TLS records, TCP overhead, and some connection setup are not visible.
- **Download bytes** primarily use `Network.loadingFinished.encodedDataLength`. The script has fallbacks for `dataReceived` and `responseReceived` when an older Lightpanda/CDP implementation does not report a useful final value. The `download_bytes_basis` field tells you which path was used.
- Redirects reuse a CDP request ID. The recorder finalizes the old hop and creates a new hop, so redirect traffic is not lost.
- Cache hits and incomplete/failed requests are flagged rather than silently treated as successful downloads. Definitive `requestServedFromCache` hits are excluded from network/cost totals; revalidations remain counted.

Kasaro's official usage documentation says its counters include forwarded HTTP headers and, for HTTPS through CONNECT/SOCKS5, encrypted TLS traffic. Proxy setup/authentication/CONNECT negotiation between client and proxy is excluded. Reporting is asynchronous, usually within 15 minutes, and long-lived connections may be reported in steps. Therefore, **CDP estimates are not an invoice**. Kasaro's console is authoritative for actual billable usage.

Official references:

- Lightpanda Cloud connection: https://lightpanda.io/docs/run-on-lightpanda-cloud/getting-started
- Lightpanda proxy configuration: https://lightpanda.io/docs/guides/configure-a-proxy
- Lightpanda Playwright/CDP: https://lightpanda.io/docs/usage/cdp/playwright
- Lightpanda Cloud limits and billing: https://lightpanda.io/docs/run-on-lightpanda-cloud/limits-and-billing
- Kasaro usage and pricing: https://kasaro.com/docs/guides/usage/

## 5. Kasaro cost and optional reconciliation

The default rate is **$0.30 per decimal GB** (`1 GB = 1,000,000,000 bytes`), with:

```text
estimated cost USD = (total upload bytes + total download bytes) / 1,000,000,000 × price per GB
```

The report also calculates cost per successful page and per 1,000 successful pages. The rate can be changed with `--price-usd-per-gb` or `KASARO_PRICE_USD_PER_GB`. These are variable bandwidth costs only; minimum top-ups, free credits, taxes, and Lightpanda/infrastructure charges are separate.

For an actual run-total reconciliation, wait for Kasaro usage to arrive and create a JSON file using **raw bytes**, not the console's binary KiB/MiB/GiB display units:

```json
{
  "uploaded_bytes": 123456789,
  "downloaded_bytes": 987654321
}
```

Then regenerate the existing report without scraping again:

```bash
python benchmark.py --report-only reports/<timestamped_run_dir> \
  --kasaro-usage-json kasaro_usage.json
```

`total_bytes` alone is also accepted when only the combined total is available. Actual usage is run-level; it is not falsely allocated to individual requests.

## Notes

Keep `.env`, tokens, proxy keys, and usage exports private. Use a conservative delay and follow Wikipedia's applicable crawling, robots, and terms policies. The benchmark measures network/scraping behavior; it does not include Lightpanda hosting, compute, storage, or other infrastructure charges.

## Conclusion

This benchmark replaces illustrative planning assumptions with per-request CDP observations from hosted Lightpanda over Kasaro residential proxies. It measures real-world Wikipedia scraping bandwidth and cost over 100 Wikipedia URLs, reporting per-request upload/download bytes, duration, status, resource type, cache/failure flags, plus totals and a Kasaro cost estimate at $0.30/GB. Each page gets a fresh browser context with cache disabled, and failed pages are recorded without stopping the run.

CDP estimates are not an invoice: Kasaro's console is authoritative for actual billable usage. For an actual run-total reconciliation, wait for Kasaro usage to arrive, export it as raw bytes in JSON form, then regenerate the report without scraping again using `--report-only` using the following command.

```bash
python benchmark.py --report-only reports/20261229_055807_864515
```
