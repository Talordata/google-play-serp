from pathlib import Path

from click.testing import CliRunner

from talordata_google_play_serp.__main__ import main


class FakeSerpClient:
    last_params: dict[str, object] = {}

    def __init__(self, config: object) -> None:
        self.config = config

    async def fetch_google_play(self, params: dict[str, object]) -> dict[str, object]:
        self.__class__.last_params = dict(params)
        return {
            "organic_results": [
                {
                    "items": [
                        {
                            "title": "Coffee App",
                            "author": "TalorData",
                            "link": "https://play.google.com/store/apps/details?id=com.example.coffee",
                        }
                    ]
                }
            ]
        }


def test_cli_exports_csv_and_debug_response(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr("talordata_google_play_serp.__main__.SerpClient", FakeSerpClient)
    output = tmp_path / "play_items.csv"
    debug_response = tmp_path / "raw-response.json"

    result = CliRunner().invoke(
        main,
        [
            "--query",
            "coffee",
            "--output",
            str(output),
            "--format",
            "csv",
            "--token",
            "talordata-token",
            "--debug-response",
            str(debug_response),
        ],
    )

    assert result.exit_code == 0
    assert "Wrote 1 items" in result.output
    assert "Coffee App" in output.read_text(encoding="utf-8")
    assert "organic_results" in debug_response.read_text(encoding="utf-8")
    assert "engine" not in FakeSerpClient.last_params
