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

from datetime import datetime

import pytz

from superset.utils.dates import datetime_to_epoch, now_as_float


def test_datetime_to_epoch_naive():
    dttm = datetime(2020, 1, 1, 0, 0, 0)
    result = datetime_to_epoch(dttm)
    # 2020-01-01 00:00:00 UTC in ms since epoch
    assert result == 1577836800000.0


def test_datetime_to_epoch_aware_utc():
    dttm = datetime(2020, 1, 1, 0, 0, 0, tzinfo=pytz.utc)
    result = datetime_to_epoch(dttm)
    assert result == 1577836800000.0


def test_datetime_to_epoch_aware_non_utc():
    eastern = pytz.timezone("US/Eastern")
    dttm = eastern.localize(datetime(2020, 1, 1, 0, 0, 0))
    result = datetime_to_epoch(dttm)
    # midnight Eastern is 5:00 UTC => 1577836800000 + 5*3600*1000
    assert result == 1577836800000.0 + 5 * 3600 * 1000


def test_datetime_to_epoch_epoch():
    dttm = datetime(1970, 1, 1, 0, 0, 0)
    result = datetime_to_epoch(dttm)
    assert result == 0.0


def test_datetime_to_epoch_with_microseconds():
    dttm = datetime(2020, 6, 15, 12, 30, 45, 500000)
    result = datetime_to_epoch(dttm)
    expected = (
        datetime(2020, 6, 15, 12, 30, 45, 500000) - datetime(1970, 1, 1)
    ).total_seconds() * 1000
    assert result == expected


def test_now_as_float_returns_positive():
    result = now_as_float()
    assert result > 0


def test_now_as_float_returns_reasonable_value():
    result = now_as_float()
    # Should be after Jan 1, 2020 (in ms)
    assert result > 1577836800000.0
