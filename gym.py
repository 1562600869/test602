#!/usr/bin/env python3
import argparse
import json
import os
import sys
from datetime import datetime, date, timedelta

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gym_data.json")


def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []


def save_data(records):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)


def cmd_checkin(args):
    if args.duration <= 0:
        print('时长必须大于0分钟')
        return
    records = load_data()
    today = date.today().isoformat()
    now = datetime.now().isoformat()
    record = {
        "date": today,
        "timestamp": now,
        "type": args.type,
        "duration": args.duration,
    }
    records.append(record)
    save_data(records)
    print(f"已打卡成功: {args.type} {args.duration}分钟 @ {today}")


def cmd_log(args):
    records = load_data()
    if not records:
        print("暂无记录")
        return
    recent = records[-10:]
    for r in recent[::-1]:
        print(f"{r['date']}  {r['type']:<8}  {r['duration']}分钟  ({r['timestamp']})")


def cmd_streak(args):
    records = load_data()
    if not records:
        print("当前连续锻炼天数: 0")
        return
    days = sorted({r["date"] for r in records})
    today = date.today()
    current = today
    if today.isoformat() not in days:
        current = today - timedelta(days=1)
    streak = 0
    while current.isoformat() in days:
        streak += 1
        current -= timedelta(days=1)
    print(f"当前连续锻炼天数: {streak}")


def cmd_week(args):
    records = load_data()
    today = date.today()
    weekday = today.weekday()
    monday = today - timedelta(days=weekday)
    weekdays_cn = ["一", "二", "三", "四", "五", "六", "日"]
    day_map = {}
    for r in records:
        d = r["date"]
        if d not in day_map:
            day_map[d] = {"types": [], "total": 0}
        day_map[d]["types"].append(r["type"])
        day_map[d]["total"] += r["duration"]
    for i in range(7):
        d = monday + timedelta(days=i)
        d_str = d.isoformat()
        info = day_map.get(d_str)
        if info:
            types_str = "+".join(info["types"])
            print(f"周{weekdays_cn[i]}：{types_str}，共{info['total']}分钟")
        else:
            print(f"周{weekdays_cn[i]}：休息")


def cmd_summary(args):
    records = load_data()
    today = date.today()
    month_days = [r for r in records if r["date"][:7] == today.strftime("%Y-%m")]
    total_count = len(month_days)
    unique_days = len({r["date"] for r in month_days})
    total_minutes = sum(r["duration"] for r in month_days)
    print(f"本月锻炼次数: {total_count}")
    print(f"本月锻炼天数: {unique_days}")
    print(f"本月总时长: {total_minutes}分钟")


def main():
    parser = argparse.ArgumentParser(description="健身打卡工具")
    sub = parser.add_subparsers(dest="command")

    p_checkin = sub.add_parser("checkin", help="打卡")
    p_checkin.add_argument("type", help="锻炼类型")
    p_checkin.add_argument("--duration", type=int, required=True, help="时长（分钟）")

    sub.add_parser("log", help="查看最近10次记录")
    sub.add_parser("streak", help="显示当前连续锻炼天数")
    sub.add_parser("week", help="查看本周每天是否有锻炼")
    sub.add_parser("summary", help="显示本月总锻炼次数和总时长")

    args = parser.parse_args()
    if args.command == "checkin":
        cmd_checkin(args)
    elif args.command == "log":
        cmd_log(args)
    elif args.command == "streak":
        cmd_streak(args)
    elif args.command == "week":
        cmd_week(args)
    elif args.command == "summary":
        cmd_summary(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
