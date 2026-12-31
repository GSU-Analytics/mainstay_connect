from unittest.mock import patch

import pytest
from click.testing import CliRunner

from mainstay_connect.fetch_CLI import fetch_cli


@pytest.mark.parametrize("endpoint", ["contacts/", "contacts", "messages/", "campaigns/"])
def test_interactive_endpoint_keeps_request_path(endpoint):
    with (
        patch("mainstay_connect.fetch_CLI.MainstayConnect") as connect,
        patch("mainstay_connect.fetch_CLI.get_interactive_params", return_value={}) as prompt,
    ):
        client = connect.return_value
        client.test_connection.return_value = {"ok": True}
        result = CliRunner().invoke(fetch_cli, ["-e", endpoint, "-o", "test", "--interactive"])

        assert result.exit_code == 0, result.exception
        prompt.assert_called_once_with(endpoint.rstrip("/"))
        client.create_pagination_wrapper.return_value.assert_called_once_with(endpoint=endpoint)


def test_unknown_interactive_endpoint_is_a_usage_error():
    with patch("mainstay_connect.fetch_CLI.MainstayConnect") as connect:
        connect.return_value.test_connection.return_value = {"ok": True}
        result = CliRunner().invoke(fetch_cli, ["-e", "unknown/", "-o", "test", "--interactive"])

        assert result.exit_code == 2
        assert "--endpoint" in result.output
        connect.return_value.create_pagination_wrapper.assert_not_called()
