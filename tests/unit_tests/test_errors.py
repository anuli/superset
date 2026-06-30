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

import pytest

from superset.errors import (
    ERROR_TYPES_TO_ISSUE_CODES_MAPPING,
    ErrorLevel,
    ISSUE_CODES,
    SupersetError,
    SupersetErrorType,
)


def test_superset_error_type_values():
    assert SupersetErrorType.FRONTEND_CSRF_ERROR == "FRONTEND_CSRF_ERROR"
    assert SupersetErrorType.GENERIC_DB_ENGINE_ERROR == "GENERIC_DB_ENGINE_ERROR"
    assert SupersetErrorType.SYNTAX_ERROR == "SYNTAX_ERROR"


def test_error_level_values():
    assert ErrorLevel.INFO == "info"
    assert ErrorLevel.WARNING == "warning"
    assert ErrorLevel.ERROR == "error"


def test_superset_error_without_issue_codes():
    error = SupersetError(
        message="Test error",
        error_type=SupersetErrorType.GENERIC_COMMAND_ERROR,
        level=ErrorLevel.ERROR,
    )
    assert error.message == "Test error"
    assert error.error_type == SupersetErrorType.GENERIC_COMMAND_ERROR
    assert error.level == ErrorLevel.ERROR
    assert error.extra is not None
    assert "issue_codes" in error.extra


def test_superset_error_with_issue_codes_mapping():
    error = SupersetError(
        message="Timeout",
        error_type=SupersetErrorType.BACKEND_TIMEOUT_ERROR,
        level=ErrorLevel.ERROR,
    )
    assert error.extra is not None
    assert "issue_codes" in error.extra
    issue_codes = error.extra["issue_codes"]
    codes = [ic["code"] for ic in issue_codes]
    assert 1000 in codes
    assert 1001 in codes


def test_superset_error_preserves_existing_extra():
    error = SupersetError(
        message="DB error",
        error_type=SupersetErrorType.GENERIC_DB_ENGINE_ERROR,
        level=ErrorLevel.ERROR,
        extra={"engine": "postgresql"},
    )
    assert error.extra is not None
    assert error.extra["engine"] == "postgresql"
    assert "issue_codes" in error.extra


def test_superset_error_no_issue_code_mapping():
    error = SupersetError(
        message="CSRF error",
        error_type=SupersetErrorType.FRONTEND_CSRF_ERROR,
        level=ErrorLevel.WARNING,
    )
    # FRONTEND_CSRF_ERROR is not in ERROR_TYPES_TO_ISSUE_CODES_MAPPING
    assert error.extra is None


def test_superset_error_to_dict_with_extra():
    error = SupersetError(
        message="Not found",
        error_type=SupersetErrorType.OBJECT_DOES_NOT_EXIST_ERROR,
        level=ErrorLevel.ERROR,
        extra={"object_type": "table"},
    )
    result = error.to_dict()
    assert result["message"] == "Not found"
    assert result["error_type"] == SupersetErrorType.OBJECT_DOES_NOT_EXIST_ERROR
    assert "extra" in result
    assert result["extra"]["object_type"] == "table"


def test_superset_error_to_dict_without_extra():
    error = SupersetError(
        message="CSRF",
        error_type=SupersetErrorType.FRONTEND_CSRF_ERROR,
        level=ErrorLevel.INFO,
    )
    result = error.to_dict()
    assert result["message"] == "CSRF"
    assert "extra" not in result


def test_issue_codes_are_all_integers():
    for code in ISSUE_CODES:
        assert isinstance(code, int)


def test_error_types_to_issue_codes_mapping_values_exist():
    for error_type, codes in ERROR_TYPES_TO_ISSUE_CODES_MAPPING.items():
        for code in codes:
            assert code in ISSUE_CODES, (
                f"Issue code {code} for {error_type} not found in ISSUE_CODES"
            )


@pytest.mark.parametrize(
    "error_type,expected_codes",
    [
        (SupersetErrorType.SYNTAX_ERROR, [1030]),
        (SupersetErrorType.DML_NOT_ALLOWED_ERROR, [1022]),
        (SupersetErrorType.CONNECTION_INVALID_PORT_ERROR, [1034]),
        (SupersetErrorType.ASYNC_WORKERS_ERROR, [1035]),
    ],
)
def test_specific_error_type_mappings(
    error_type: SupersetErrorType,
    expected_codes: list[int],
):
    assert ERROR_TYPES_TO_ISSUE_CODES_MAPPING[error_type] == expected_codes
