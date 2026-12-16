"""农历与节气工具函数。"""
from __future__ import annotations

from datetime import date

from lunar_lite import lunar_year_stem_branch, solar_term_on, solar_to_lunar

from .config import LUNAR_FESTIVALS

_DIGITS = "零一二三四五六七八九"


def get_lunar_festival(day: date) -> str:
    """返回公历日期对应的农历节日，没有则返回空字符串。闰月不重复过节。"""
    lunar = solar_to_lunar(day)
    if lunar.is_leap_month:
        return ""
    return LUNAR_FESTIVALS.get((lunar.month, lunar.day), "")


def get_lunar_day_name(day: date) -> str:
    """返回农历日名，如「初一」「廿三」。"""
    return solar_to_lunar(day).chinese_day_name()


def get_solar_term(day: date) -> str:
    """返回当天交节的节气名（北京时间），没有则返回空字符串。"""
    term = solar_term_on(day)
    return term.chinese_name if term else ""


def format_lunar_date(day: date) -> str:
    """返回完整的农历日期，如「二零二五年闰六月初一 乙巳年 (蛇年)」。"""
    lunar = solar_to_lunar(day)
    year = "".join(_DIGITS[int(digit)] for digit in str(lunar.year))
    month = lunar.chinese_month_name().replace("十二月", "腊月")
    day_name = lunar.chinese_day_name().replace("廿", "二十")
    stem_branch = lunar_year_stem_branch(lunar.year)
    return f"{year}年{month}{day_name} {stem_branch}年 ({stem_branch.zodiac}年)"
