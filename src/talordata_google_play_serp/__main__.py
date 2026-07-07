import asyncio
import json

from pathlib import Path

import click

from talordata_google_play_serp.cleaner import clean_google_play_response, read_serp_error
from talordata_google_play_serp.client import SerpClient, SerpClientConfig
from talordata_google_play_serp.exporter import write_items_csv, write_items_json
from talordata_google_play_serp.settings import talordata_serp_settings


def _add_param(params: dict[str, object], key: str, value: object | None) -> None:
    if value is not None and str(value).strip():
        params[key] = value


@click.command()
@click.option("--query", "-q", required=True, help="Google Play search query.")
@click.option("--google-domain", default="google.com", show_default=True)
@click.option("--gl", default="us", show_default=True, help="Google country code.")
@click.option("--hl", default="en", show_default=True, help="Google language code.")
@click.option("--num", default=None, type=int)
@click.option("--start", default=None, type=int)
@click.option("--output", default="play_items.json", show_default=True)
@click.option("--format", "output_format", default="json", show_default=True, type=click.Choice(["json", "csv"]))
@click.option("--endpoint", default=None, help="TalorData SERP upstream endpoint.")
@click.option("--token", default=None, help="TalorData SERP API token.")
@click.option("--debug-response", default=None, help="Write the raw TalorData SERP response to a JSON file.")
def main(
    query: str | None,
    google_domain: str,
    gl: str,
    hl: str,
    num: int | None,
    start: int | None,
    output: str,
    output_format: str,
    endpoint: str | None,
    token: str | None,
    debug_response: str | None,
) -> None:
    api_token = token or talordata_serp_settings.serp_api_token
    if not api_token:
        raise click.ClickException("Missing TalorData SERP token. Set TALORDATA_SERP_API_TOKEN or pass --token.")

    params: dict[str, object] = {
        "google_domain": google_domain,
        "gl": gl,
        "hl": hl,
    }
    _add_param(params, "q", query)
    _add_param(params, "num", num)
    _add_param(params, "start", start)

    client = SerpClient(
        SerpClientConfig(
            endpoint=endpoint or talordata_serp_settings.serp_endpoint,
            api_token=api_token,
            timeout_seconds=talordata_serp_settings.serp_timeout_seconds,
        )
    )
    response = asyncio.run(client.fetch_google_play(params))
    if debug_response:
        Path(debug_response).write_text(json.dumps(response, ensure_ascii=False, indent=2), encoding="utf-8")
    items = clean_google_play_response(response)
    if not items and (message := read_serp_error(response)):
        raise click.ClickException(message)

    output_path = Path(output)
    if output_format == "csv":
        write_items_csv(output_path, items)
    else:
        write_items_json(output_path, items)
    click.echo(f"Wrote {len(items)} items to {output_path}")


if __name__ == "__main__":
    main()
