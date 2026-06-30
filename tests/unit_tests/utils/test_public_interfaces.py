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

from superset.utils.public_interfaces import (
    compute_class_hash,
    compute_func_hash,
    compute_hash,
    get_warning_message,
)


def sample_function(x: int, y: str = "default") -> bool:
    return True


def another_function(a: float) -> None:
    pass


class SampleClass:
    def __init__(self, value: int) -> None:
        self.value = value

    def public_method(self, x: int) -> str:
        return str(x)

    def another_public(self) -> None:
        pass

    def _private_method(self) -> None:
        pass


class EmptyClass:
    pass


def test_compute_func_hash_deterministic():
    hash1 = compute_func_hash(sample_function)
    hash2 = compute_func_hash(sample_function)
    assert hash1 == hash2


def test_compute_func_hash_different_signatures():
    hash1 = compute_func_hash(sample_function)
    hash2 = compute_func_hash(another_function)
    assert hash1 != hash2


def test_compute_func_hash_returns_string():
    result = compute_func_hash(sample_function)
    assert isinstance(result, str)
    assert len(result) > 0


def test_compute_class_hash_deterministic():
    hash1 = compute_class_hash(SampleClass)
    hash2 = compute_class_hash(SampleClass)
    assert hash1 == hash2


def test_compute_class_hash_different_classes():
    hash1 = compute_class_hash(SampleClass)
    hash2 = compute_class_hash(EmptyClass)
    assert hash1 != hash2


def test_compute_class_hash_returns_string():
    result = compute_class_hash(SampleClass)
    assert isinstance(result, str)
    assert len(result) > 0


def test_compute_hash_function():
    result = compute_hash(sample_function)
    expected = compute_func_hash(sample_function)
    assert result == expected


def test_compute_hash_class():
    result = compute_hash(SampleClass)
    expected = compute_class_hash(SampleClass)
    assert result == expected


def test_compute_hash_invalid_object():
    with pytest.raises(Exception, match="Invalid object"):
        compute_hash("not a function or class")


def test_get_warning_message_contains_object_name():
    expected_hash = "abc123"
    message = get_warning_message(sample_function, expected_hash)
    assert "sample_function" in message
    assert expected_hash in message
    assert "SIP-57" in message


def test_get_warning_message_contains_file_info():
    message = get_warning_message(sample_function, "hash123")
    assert "line" in message
    assert __file__ in message or "test_public_interfaces" in message
