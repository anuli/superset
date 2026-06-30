# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.

import sys
from types import ModuleType
from unittest.mock import MagicMock

from superset.constants import PASSWORD_MASK

# Mock the SSHTunnel model import to avoid needing full app initialization
mock_models_module = ModuleType("superset.databases.ssh_tunnel.models")
mock_models_module.SSHTunnel = MagicMock  # type: ignore
sys.modules.setdefault("superset.databases.ssh_tunnel.models", mock_models_module)

from superset.utils.ssh_tunnel import (  # noqa: E402
    DEFAULT_PORTS,
    get_default_port,
    mask_password_info,
    unmask_password_info,
)


def test_default_ports():
    assert DEFAULT_PORTS["postgresql"] == 5432
    assert DEFAULT_PORTS["mysql"] == 3306
    assert DEFAULT_PORTS["oracle"] == 1521
    assert DEFAULT_PORTS["mssql"] == 1433


def test_get_default_port_known_backend():
    assert get_default_port("postgresql") == 5432
    assert get_default_port("mysql") == 3306


def test_get_default_port_unknown_backend():
    assert get_default_port("sqlite") is None
    assert get_default_port("unknown_db") is None


def test_mask_password_info_all_fields():
    tunnel = {
        "server_address": "host.example.com",
        "server_port": 22,
        "username": "user",
        "password": "secret123",
        "private_key": "-----BEGIN RSA PRIVATE KEY-----...",
        "private_key_password": "keypass",
    }
    result = mask_password_info(tunnel)
    assert result["password"] == PASSWORD_MASK
    assert result["private_key"] == PASSWORD_MASK
    assert result["private_key_password"] == PASSWORD_MASK
    assert result["server_address"] == "host.example.com"
    assert result["username"] == "user"


def test_mask_password_info_no_sensitive_fields():
    tunnel = {
        "server_address": "host.example.com",
        "server_port": 22,
        "username": "user",
    }
    result = mask_password_info(tunnel)
    assert "password" not in result
    assert "private_key" not in result
    assert "private_key_password" not in result


def test_mask_password_info_partial_fields():
    tunnel = {
        "server_address": "host.example.com",
        "password": "secret",
    }
    result = mask_password_info(tunnel)
    assert result["password"] == PASSWORD_MASK
    assert "private_key" not in result


def test_unmask_password_info_masked_values():
    model = MagicMock()
    model.password = "real_password"  # noqa: S105
    model.private_key = "real_key"
    model.private_key_password = "real_key_pass"  # noqa: S105

    tunnel = {
        "server_address": "host.example.com",
        "password": PASSWORD_MASK,
        "private_key": PASSWORD_MASK,
        "private_key_password": PASSWORD_MASK,
    }
    result = unmask_password_info(tunnel, model)
    assert result["password"] == "real_password"  # noqa: S105
    assert result["private_key"] == "real_key"
    assert result["private_key_password"] == "real_key_pass"  # noqa: S105


def test_unmask_password_info_new_values():
    model = MagicMock()
    model.password = "old_password"  # noqa: S105

    tunnel = {
        "server_address": "host.example.com",
        "password": "new_password",
    }
    result = unmask_password_info(tunnel, model)
    assert result["password"] == "new_password"  # noqa: S105


def test_unmask_password_info_no_password_field():
    model = MagicMock()
    tunnel = {
        "server_address": "host.example.com",
    }
    result = unmask_password_info(tunnel, model)
    assert "password" not in result
