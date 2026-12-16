"""农历、节气工具函数与日历模式测试。"""
from datetime import date, datetime
from unittest.mock import patch

import pytest

from core import json_content
from core.lunar import format_lunar_date, get_lunar_day_name, get_lunar_festival, get_solar_term


@pytest.mark.parametrize(
    ("day", "term"),
    [
        (date(2024, 2, 4), "立春"),
        (date(2025, 9, 23), "秋分"),
        (date(2027, 8, 8), "立秋"),
        (date(2028, 1, 20), "大寒"),
        (date(2029, 9, 23), "秋分"),
        (date(2030, 7, 23), "大暑"),
        (date(2031, 2, 4), "立春"),
    ],
)
def test_solar_term(day, term):
    assert get_solar_term(day) == term


@pytest.mark.parametrize("day", [date(2025, 9, 22), date(2027, 8, 7), date(2028, 1, 21)])
def test_day_without_solar_term(day):
    assert get_solar_term(day) == ""


def test_lunar_festival():
    assert get_lunar_festival(date(2025, 1, 29)) == "春节"
    assert get_lunar_festival(date(2025, 10, 6)) == "中秋节"
    assert get_lunar_festival(date(2025, 10, 7)) == ""


def test_festival_is_not_repeated_in_leap_month():
    # 2028 年有五月和闰五月，端午节只在五月初五
    assert get_lunar_festival(date(2028, 5, 28)) == "端午节"
    assert format_lunar_date(date(2028, 6, 27)) == "二零二八年闰五月初五 戊申年 (猴年)"
    assert get_lunar_festival(date(2028, 6, 27)) == ""


@pytest.mark.parametrize(
    ("day", "text"),
    [
        (date(2024, 2, 10), "二零二四年正月初一 甲辰年 (龙年)"),
        (date(2025, 7, 25), "二零二五年闰六月初一 乙巳年 (蛇年)"),
        (date(2025, 1, 20), "二零二四年腊月二十一 甲辰年 (龙年)"),
    ],
)
def test_format_lunar_date(day, text):
    assert format_lunar_date(day) == text


def test_lunar_day_name():
    assert get_lunar_day_name(date(2025, 1, 20)) == "廿一"


@pytest.mark.parametrize(
    ("today", "labels", "festival"),
    [
        (datetime(2025, 9, 23, 8), {"22": ("初一", "lunar"), "23": ("秋分", "solar_term")}, "秋分"),
        (datetime(2028, 6, 27, 8), {"1": ("儿童节", "festival"), "27": ("初五", "lunar")}, ""),
    ],
)
async def test_calendar_grid(today, labels, festival):
    with patch.object(json_content, "datetime", wraps=datetime) as fake_datetime:
        fake_datetime.now.return_value = today
        result = await json_content._generate_computed_content({}, {"provider": "calendar_grid"}, {})
    for day, (label, label_type) in labels.items():
        assert (result["day_labels"][day], result["day_label_types"][day]) == (label, label_type)
    assert result["festival"] == festival
    assert result["lunar_date"] == f"农历{format_lunar_date(today)}"
