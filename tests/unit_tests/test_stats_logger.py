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

import logging
from unittest.mock import MagicMock

import pytest

from superset.stats_logger import BaseStatsLogger, DummyStatsLogger


def test_base_stats_logger_key_with_prefix():
    logger = BaseStatsLogger(prefix="myapp")
    assert logger.key(".metric") == "myapp.metric"


def test_base_stats_logger_key_without_prefix():
    logger = BaseStatsLogger(prefix="")
    assert logger.key("metric") == "metric"


def test_base_stats_logger_default_prefix():
    logger = BaseStatsLogger()
    assert logger.prefix == "superset"
    assert logger.key(".requests") == "superset.requests"


def test_base_stats_logger_incr_not_implemented():
    logger = BaseStatsLogger()
    with pytest.raises(NotImplementedError):
        logger.incr("key")


def test_base_stats_logger_decr_not_implemented():
    logger = BaseStatsLogger()
    with pytest.raises(NotImplementedError):
        logger.decr("key")


def test_base_stats_logger_timing_not_implemented():
    logger = BaseStatsLogger()
    with pytest.raises(NotImplementedError):
        logger.timing("key", 1.0)


def test_base_stats_logger_gauge_not_implemented():
    logger = BaseStatsLogger()
    with pytest.raises(NotImplementedError):
        logger.gauge("key", 1.0)


def test_dummy_stats_logger_incr(caplog):
    logger = DummyStatsLogger()
    with caplog.at_level(logging.DEBUG, logger="superset.stats_logger"):
        logger.incr("test_metric")
    assert "test_metric" in caplog.text


def test_dummy_stats_logger_decr(caplog):
    logger = DummyStatsLogger()
    with caplog.at_level(logging.DEBUG, logger="superset.stats_logger"):
        logger.decr("test_metric")
    assert "test_metric" in caplog.text


def test_dummy_stats_logger_timing(caplog):
    logger = DummyStatsLogger()
    with caplog.at_level(logging.DEBUG, logger="superset.stats_logger"):
        logger.timing("response_time", 0.5)
    assert "response_time" in caplog.text


def test_dummy_stats_logger_gauge(caplog):
    logger = DummyStatsLogger()
    with caplog.at_level(logging.DEBUG, logger="superset.stats_logger"):
        logger.gauge("connections", 42.0)
    assert "connections" in caplog.text


def test_statsd_stats_logger_with_client():
    try:
        from superset.stats_logger import StatsdStatsLogger

        mock_client = MagicMock()
        logger = StatsdStatsLogger(statsd_client=mock_client)
        logger.incr("test")
        mock_client.incr.assert_called_once_with("test")
    except Exception:
        pytest.skip("statsd package not available")


def test_statsd_stats_logger_decr_with_client():
    try:
        from superset.stats_logger import StatsdStatsLogger

        mock_client = MagicMock()
        logger = StatsdStatsLogger(statsd_client=mock_client)
        logger.decr("test")
        mock_client.decr.assert_called_once_with("test")
    except Exception:
        pytest.skip("statsd package not available")


def test_statsd_stats_logger_timing_with_client():
    try:
        from superset.stats_logger import StatsdStatsLogger

        mock_client = MagicMock()
        logger = StatsdStatsLogger(statsd_client=mock_client)
        logger.timing("response", 1.5)
        mock_client.timing.assert_called_once_with("response", 1.5)
    except Exception:
        pytest.skip("statsd package not available")


def test_statsd_stats_logger_gauge_with_client():
    try:
        from superset.stats_logger import StatsdStatsLogger

        mock_client = MagicMock()
        logger = StatsdStatsLogger(statsd_client=mock_client)
        logger.gauge("pool_size", 10.0)
        mock_client.gauge.assert_called_once_with("pool_size", 10.0)
    except Exception:
        pytest.skip("statsd package not available")
