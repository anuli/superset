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

from unittest.mock import MagicMock

from superset.utils.feature_flag_manager import FeatureFlagManager


def test_init():
    manager = FeatureFlagManager()
    assert manager._feature_flags == {}
    assert manager._get_feature_flags_func is None
    assert manager._is_feature_enabled_func is None


def test_init_app():
    manager = FeatureFlagManager()
    app = MagicMock()
    app.config = {
        "GET_FEATURE_FLAGS_FUNC": None,
        "IS_FEATURE_ENABLED_FUNC": None,
        "DEFAULT_FEATURE_FLAGS": {"FEATURE_A": True, "FEATURE_B": False},
        "FEATURE_FLAGS": {"FEATURE_C": True},
    }
    manager.init_app(app)
    assert manager._feature_flags == {
        "FEATURE_A": True,
        "FEATURE_B": False,
        "FEATURE_C": True,
    }


def test_get_feature_flags_without_custom_func():
    manager = FeatureFlagManager()
    manager._feature_flags = {"FEAT_A": True, "FEAT_B": False}
    manager._get_feature_flags_func = None
    manager._is_feature_enabled_func = None
    result = manager.get_feature_flags()
    assert result == {"FEAT_A": True, "FEAT_B": False}


def test_get_feature_flags_with_get_func():
    manager = FeatureFlagManager()
    manager._feature_flags = {"FEAT_A": True, "FEAT_B": False}
    manager._get_feature_flags_func = lambda flags: {
        **flags,
        "FEAT_EXTRA": True,
    }
    manager._is_feature_enabled_func = None
    result = manager.get_feature_flags()
    assert result == {"FEAT_A": True, "FEAT_B": False, "FEAT_EXTRA": True}


def test_get_feature_flags_with_is_enabled_func():
    manager = FeatureFlagManager()
    manager._feature_flags = {"FEAT_A": True, "FEAT_B": False}
    manager._get_feature_flags_func = None
    manager._is_feature_enabled_func = lambda name, default: not default
    result = manager.get_feature_flags()
    assert result == {"FEAT_A": False, "FEAT_B": True}


def test_is_feature_enabled_true():
    manager = FeatureFlagManager()
    manager._feature_flags = {"FEAT_A": True}
    manager._get_feature_flags_func = None
    manager._is_feature_enabled_func = None
    assert manager.is_feature_enabled("FEAT_A") is True


def test_is_feature_enabled_false():
    manager = FeatureFlagManager()
    manager._feature_flags = {"FEAT_A": False}
    manager._get_feature_flags_func = None
    manager._is_feature_enabled_func = None
    assert manager.is_feature_enabled("FEAT_A") is False


def test_is_feature_enabled_missing_feature():
    manager = FeatureFlagManager()
    manager._feature_flags = {"FEAT_A": True}
    manager._get_feature_flags_func = None
    manager._is_feature_enabled_func = None
    assert manager.is_feature_enabled("FEAT_NONEXISTENT") is False


def test_is_feature_enabled_with_custom_func():
    manager = FeatureFlagManager()
    manager._feature_flags = {"FEAT_A": True, "FEAT_B": False}
    manager._get_feature_flags_func = None
    manager._is_feature_enabled_func = lambda name, default: name == "FEAT_A"
    assert manager.is_feature_enabled("FEAT_A") is True
    assert manager.is_feature_enabled("FEAT_B") is False


def test_is_feature_enabled_custom_func_missing_feature():
    manager = FeatureFlagManager()
    manager._feature_flags = {"FEAT_A": True}
    manager._get_feature_flags_func = None
    manager._is_feature_enabled_func = lambda name, default: True
    assert manager.is_feature_enabled("NONEXISTENT") is False


def test_feature_flags_override_default():
    manager = FeatureFlagManager()
    app = MagicMock()
    app.config = {
        "GET_FEATURE_FLAGS_FUNC": None,
        "IS_FEATURE_ENABLED_FUNC": None,
        "DEFAULT_FEATURE_FLAGS": {"FEAT_A": False},
        "FEATURE_FLAGS": {"FEAT_A": True},
    }
    manager.init_app(app)
    assert manager._feature_flags["FEAT_A"] is True


def test_get_feature_flags_deep_copies():
    manager = FeatureFlagManager()
    original = {"FEAT_A": True}
    manager._feature_flags = original
    manager._get_feature_flags_func = lambda flags: flags
    manager._is_feature_enabled_func = None
    result = manager.get_feature_flags()
    result["FEAT_A"] = False
    # original should not be mutated
    assert manager._feature_flags["FEAT_A"] is True
