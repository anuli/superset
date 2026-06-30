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

import pandas as pd

from superset.utils.pandas import detect_datetime_format


def test_detect_iso_format():
    series = pd.Series(
        ["2020-01-01 12:00:00", "2020-02-15 08:30:00", "2020-03-20 16:45:00"]
    )
    result = detect_datetime_format(series)
    assert result == "%Y-%m-%d %H:%M:%S"


def test_detect_date_only_format():
    series = pd.Series(["2020-01-01", "2020-02-15", "2020-03-20"])
    result = detect_datetime_format(series)
    assert result == "%Y-%m-%d"


def test_detect_iso_t_format():
    series = pd.Series(["2020-01-01T12:00:00", "2020-02-15T08:30:00"])
    result = detect_datetime_format(series)
    assert result == "%Y-%m-%dT%H:%M:%S"


def test_detect_iso_z_format():
    series = pd.Series(["2020-01-01T12:00:00Z", "2020-02-15T08:30:00Z"])
    result = detect_datetime_format(series)
    assert result == "%Y-%m-%dT%H:%M:%SZ"


def test_detect_us_date_format():
    series = pd.Series(["01/15/2020", "02/28/2020", "12/31/2020"])
    result = detect_datetime_format(series)
    assert result == "%m/%d/%Y"


def test_detect_compact_format():
    series = pd.Series(["20200101", "20200215", "20200320"])
    result = detect_datetime_format(series)
    assert result == "%Y%m%d"


def test_detect_empty_series():
    series = pd.Series([], dtype=str)
    result = detect_datetime_format(series)
    assert result is None


def test_detect_all_null_series():
    series = pd.Series([None, None, None])
    result = detect_datetime_format(series)
    assert result is None


def test_detect_unrecognized_format():
    series = pd.Series(["not a date", "also not", "nope"])
    result = detect_datetime_format(series)
    assert result is None


def test_detect_with_sample_size():
    dates = [f"2020-01-{i:02d}" for i in range(1, 31)]
    series = pd.Series(dates)
    result = detect_datetime_format(series, sample_size=5)
    assert result == "%Y-%m-%d"


def test_detect_numeric_series():
    series = pd.Series([20200101, 20200215, 20200320])
    result = detect_datetime_format(series)
    assert result == "%Y%m%d"
