from Kitchen_obj import Kitchen as kitch
from ConsoleGUI import console_yn_select
from config import clear_con,width,cursor_cent,left_just_cent,program_title

def console_ask_hours(plan_week):
    while True:
        console_display_hor(plan_week.week_dates,plan_week.day_list)
        print("What times do you get home? (assumes PM)".center(width))
        print("[8:00,free,3:30] (means Monday at 8pm, Tuesday don't worry about it, Wednesday at 3:30pm - ex if 3 day week started on Monday)".center(width))

        work_times = input(cursor_cent).split(",")
        if len(work_times) != len(plan_week.dates):
            print("Please enter times for all days seperated by commas, including those free".center(width))
        else:
            console_display_hor(plan_week.week_dates,plan_week.day_list,work_times)
            times_correct = console_yn_select("Do the times above look correct?")
            if times_correct: return max_cook_time_convert(work_times)

def console_display_hor(dates_list,day_list,work_time = None):
    all_dates = f"".join(f"{dates:<14}" for dates in dates_list)
    all_day = f"".join(f"{day:<14}" for day in day_list)
    print("\n" + f"{all_dates}".center(width))
    print(f"{all_day}".center(width) + "\n")
    if work_time is None: print ("\n")

    if work_time is not None:
        all_times = f"".join(f"{times:<14}" for times in work_time)
        print("\n" + f"{all_times}".center(width))


def max_cook_time_convert(pm_hours:list[str]):
    x_times = []
    for hour in pm_hours:
        if ":" in hour:
            hours,minutes = hour.split(":")
            if hours == "12": hours = "0"
            x_times.append(int(hours) + (int(minutes)/60))
        else:
            if hour.lower() in ("12", "free"): hour = "0"
            x_times.append(int(hour))

    max_cook_time = []
    #Uses a non-linear slope to convert time to max_cook time then rounded in 15 minute increments
    #Example: 8pm (8) converts to 30 minute cook time, 5:30pm (5.5) converts to 90 minutes
    #current max is 5.25 hours, min is 15 minutes
    for x in x_times:
        max_time = 3.855912 + (309.476 - 3.855912)/(1 + (x/4.274813)**4.079218)
        max_time = round(max_time/15)*15
        if max_time == 0: max_time = 15
        max_cook_time.append(max_time)

    return max_cook_time



def console_ask_chefs(chef_list):
    pass

